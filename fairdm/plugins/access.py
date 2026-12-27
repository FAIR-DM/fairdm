"""One access decision, consulted by both navigation and dispatch through :func:`can_open`."""

from __future__ import annotations

import inspect
import logging
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django.db.models import Model
    from django.http import HttpRequest

logger = logging.getLogger(__name__)

_MEMO_ATTR = "_fairdm_plugin_perm_cache"
VISIBLE_MEMO_ATTR = "_fairdm_plugin_visible_cache"


def record_is_visible(request: HttpRequest, obj: Model | None) -> bool:
    """Say whether the request's user may see a project, dataset, sample or measurement.

    The rule the record's own page applies. Every plugin page of such a record
    applies it before its own ``check`` and ``permission``, so a page that states
    no rule, or ``check = True``, never opens a private record for someone who
    cannot see it. Any other record, such as a person, and no record at all,
    pass. The answer is memoised on the request, so a page with many tabs asks
    once.

    Args:
        request: The current request.
        obj: The record, or ``None``.

    Returns:
        True when the user may see the record.
    """
    from fairdm.core.dataset.models import Dataset
    from fairdm.core.dataset.plugins import dataset_is_visible
    from fairdm.core.measurement.models import Measurement
    from fairdm.core.project.models import Project
    from fairdm.core.project.plugins import project_is_visible
    from fairdm.core.sample.models import Sample

    if obj is None or not isinstance(obj, (Project, Dataset, Sample, Measurement)):
        return True
    memo: dict[tuple[str, Any], bool] | None = getattr(request, VISIBLE_MEMO_ATTR, None)
    if memo is None:
        memo = {}
        setattr(request, VISIBLE_MEMO_ATTR, memo)
    key = (obj._meta.concrete_model._meta.label, obj.pk)  # type: ignore[union-attr]
    if key not in memo:
        if isinstance(obj, Project):
            memo[key] = project_is_visible(request, obj)
        elif isinstance(obj, Dataset):
            memo[key] = dataset_is_visible(request, obj)
        else:
            base = Sample if isinstance(obj, Sample) else Measurement
            visible = base.objects.visible_to(request.user)
            memo[key] = visible.filter(pk=obj.pk).exists()
    return memo[key]


def is_instance_of(*model_classes: type[Model]) -> Callable[..., bool]:
    """Return a predicate that passes when the record is one of ``model_classes``.

    A record of ``None`` passes, so the plugin is admitted where no record is in hand.

    Args:
        *model_classes: The accepted model classes.

    Returns:
        A ``check(request, obj)`` predicate.

    Example:
        Narrow a plugin to one subtype of a polymorphic record::

            class RockAnalysis(Plugin, FairDMTemplateView):
                check = staticmethod(is_instance_of(RockSample))
    """

    def check(request: HttpRequest, obj: Model | None) -> bool:
        """Pass when there is no record or it is one of the model classes."""
        if obj is None:
            return True
        return isinstance(obj, model_classes)

    return check


def has_perm(request: HttpRequest, permission: str, obj: Model | None = None) -> bool:
    """Resolve ``permission`` for the request's user, memoised for the life of the request.

    Args:
        request: The current request.
        permission: The permission codename, with app label.
        obj: The record to check against, if any.

    Returns:
        True when the user holds the permission on the record, or with no record, for the
        whole model. On a record, a model-wide grant counts only when it is held through a
        shipped portal role (:mod:`fairdm.backends`).
    """
    cache: dict[tuple[Any, ...], bool] | None = getattr(request, _MEMO_ATTR, None)
    if cache is None:
        cache = {}
        setattr(request, _MEMO_ATTR, cache)

    # Keyed by label and pk, never `id()`, which CPython reuses for short-lived objects.
    if obj is None:
        key: tuple[Any, ...] = (permission, None)
    else:
        key = (permission, obj._meta.label, obj.pk)

    if key not in cache:
        cache[key] = request.user.has_perm(permission, obj)
    return cache[key]


#: The action each level stands for, as it appears in a core record's permission names.
LEVEL_ACTIONS = {"view": "view", "edit": "change", "manage": "delete"}


def holds_level(request: HttpRequest, level: str, obj: Model | None) -> bool:
    """Say whether the viewer holds a level on a project, dataset, sample or measurement.

    The level is asked as the permission the record's own pages are opened with:
    ``view_<model>``, ``change_<model>`` or ``delete_<model>``, resolved by :func:`has_perm`.
    So a level held on a record above counts, and so does the permission held through a
    shipped portal role. A visitor holds no level, on a public record as on a private one: the question is
    who is on the record's team, not who may read it.

    Args:
        request: The current request.
        level: ``"view"``, ``"edit"`` or ``"manage"``.
        obj: The record asked about.

    Returns:
        True when the viewer holds the level or a higher one. False when there is no record,
        or it is not a project, dataset, sample or measurement.

    Raises:
        ValueError: ``level`` is not one of the three.
    """
    from fairdm.contrib.contributors.access import RecordAccess

    if level not in LEVEL_ACTIONS:
        msg = f"{level!r} is not a level; use one of {', '.join(LEVEL_ACTIONS)}"
        raise ValueError(msg)
    if not RecordAccess.is_core_record(obj):
        return False
    meta = RecordAccess(obj).model._meta
    permission = f"{meta.app_label}.{LEVEL_ACTIONS[level]}_{meta.model_name}"
    return has_perm(request, permission, obj)


def resolve_check(view_class: type) -> Callable[..., bool] | bool:
    """Read a view's predicate as declared, without invoking the descriptor protocol.

    Args:
        view_class: The view class.

    Returns:
        The ``check`` attribute, or True when the view declares none.
    """
    check: Callable[..., bool] | bool = inspect.getattr_static(
        view_class, "check", True
    )
    return check


def check_is_valid(check: Any) -> bool:
    """Report whether ``check`` is a bool or a callable that :func:`can_open` can evaluate.

    A ``classmethod`` object is neither but is truthy, so it would publish a page meant to be hidden.

    Args:
        check: The value read from a view's ``check`` attribute.

    Returns:
        True when the value is a bool or callable.
    """
    return isinstance(check, bool) or callable(check)


def can_open(
    view_class: type,
    request: HttpRequest,
    obj: Model | None = None,
) -> bool:
    """Decide whether the user may open this view for this record.

    The record's visibility comes first (:func:`record_is_visible`): no page
    opens a record its reader may not see. Then the view answers for itself:
    only its own ``check`` and ``permission`` are read. An additional view listed
    in a plugin's ``extra_views`` takes nothing from that plugin, so it states its
    own rule.

    Args:
        view_class: The plugin or additional view class.
        request: The current request.
        obj: The record the page belongs to, if any.

    Returns:
        True when the predicate and every required permission pass.
    """
    if not record_is_visible(request, obj):
        return False

    check = resolve_check(view_class)

    if callable(check):
        if not check(request, obj):
            return False
    elif not check:
        return False

    permission = getattr(view_class, "permission", None)
    if permission:
        permissions = [permission] if isinstance(permission, str) else list(permission)
        return all(has_perm(request, perm, obj) for perm in permissions)

    return True


def menu_check(view_class: type) -> Callable[..., bool]:
    """Adapt :func:`can_open` to the ``check(request, **kwargs)`` signature ``flex_menu`` calls.

    Args:
        view_class: The plugin or additional view class.

    Returns:
        A predicate that hides the entry when the check raises.
    """

    def check(request: HttpRequest, **kwargs: Any) -> bool:
        """Evaluate :func:`can_open`, hiding the entry on any error."""
        try:
            return can_open(view_class, request, kwargs.get("object"))
        except Exception:
            # flex_menu catches nothing, so raising would fail the whole page render.
            logger.exception(
                "Plugin visibility check failed for %s; hiding the entry",
                view_class.__name__,
            )
            return False

    return check
