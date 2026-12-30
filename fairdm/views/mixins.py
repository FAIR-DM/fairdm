"""Mixins for views nested behind the detail page of a core model."""

from __future__ import annotations

from functools import cached_property

from django.db.models import Model
from django.shortcuts import get_object_or_404
from mvp.views import PageWidth

from fairdm.contributors.services.crediting import Crediting
from fairdm.core.utils import get_non_polymorphic_instance
from fairdm.core.vocabularies import CREATOR_ROLES
from fairdm.utils import get_model_class


class RelatedObjectMixin:
    """Fetch a related object from the URL and add it to the context.

    Meant for views behind the detail page of a core model, such as plugins. The
    object is looked up by the URL keyword named in ``base_object_url_kwarg``.

    Attributes:
        base_model: The model class the related object is fetched from.
        base_object_url_kwarg: Name of the URL keyword holding the object's uuid.

    Example:
        class SampleListView(RelatedObjectMixin, ListView):
            def get_queryset(self):
                return Sample.all_objects.visible_to(self.request.user).filter(
                    dataset=self.base_object
                )
    """

    base_model: Model | None = None
    base_object_url_kwarg = "uuid"

    def get_related_model(self):
        """Resolve the related model class from the uuid in the URL.

        Returns:
            The model class the uuid belongs to.
        """
        return get_model_class(self.kwargs.get(self.base_object_url_kwarg))

    @cached_property
    def base_object(self):
        """Fetch the related object named by the uuid in the URL.

        Responds with a 404 when no such object exists or the user may not see it. A
        record kind with ``all_objects`` is read through
        ``all_objects.visible_to(user)``, so a team member reaches a private record of
        their own; any other model is read through its default manager.

        Returns:
            The instance of ``base_model`` with that uuid.
        """
        uuid = self.kwargs.get(self.base_object_url_kwarg)
        every = getattr(self.base_model, "all_objects", None)
        if every is not None:
            source = every.visible_to(self.request.user)
        else:
            source = self.base_model
        obj = get_object_or_404(source, uuid=uuid)
        if hasattr(obj, "polymorphic_model_marker"):
            self.non_polymorphic = get_non_polymorphic_instance(obj)
        return obj

    def get_context_data(self, **kwargs):
        """Add the related object, its model and the model name to the context."""
        context = super().get_context_data(**kwargs)
        context["base_object"] = self.base_object
        context["base_model"] = self.base_model
        context["base_model_name"] = self.base_model._meta.model_name
        context["non_polymorphic_object"] = get_non_polymorphic_instance(
            self.base_object
        )
        context[self.base_model._meta.model_name] = self.base_object
        return context


class CreatedByUserMixin:
    """Record the user who creates an object, and credit them as its creator.

    Put it before the create view in the bases. The creator is listed at the manage
    level with the roles in ``CREATOR_ROLES``. A superuser is recorded as the creator
    but not credited.
    """

    def form_valid(self, form):
        """Set ``created_by`` from the request, save, then credit the creator.

        Args:
            form: The validated create form.

        Returns:
            The response of the create view.
        """
        # `created_by` is editable=False, so it is set from the request user, never the
        # form.
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        Crediting(self.object).make_creator(self.request.user, roles=CREATOR_ROLES)
        return response


class RecordCardListMixin:
    """Lay out a list of record cards as the project and dataset lists are.

    One card per row, a page one step narrower than a list's default, and the filters in
    a panel that slides in from the end at every width rather than a column beside the
    list on a wide screen. List it before ``FairDMListView``.
    """

    grid = {"cols": 1, "gap": 4}
    page_width = PageWidth.MEDIUM
    filter_panel_attrs = {"position": "end", "breakpoint": False}
    page_class = "record-list"
