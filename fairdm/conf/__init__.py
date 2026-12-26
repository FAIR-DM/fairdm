"""FairDM configuration package: settings baseline, environment layers and addons.

Provides a production-ready Django configuration baseline, layered with
environment overrides selected by the DJANGO_ENV variable, and addon
integration.

Also holds ``record``, the provenance of the layers ``setup()`` composes.
``setup()`` snapshots the caller's scope before and after each layer's
``include()`` call and records the delta: the uppercase setting names that layer
wrote. Each layer's entry holds names only, because the scope holds ``SECRET_KEY`` and the
database and email passwords. The record lives here rather than in settings so it never
appears in a settings dump. ``show_config`` reads it after ``django.setup()``.

At the end of ``setup()`` the record also keeps the composed scope, values included, in
memory. It exists for one comparison: whether a setting's resolved value differs from what
``setup()`` composed, which means the portal's settings module changed it afterwards. The
values are never printed or logged.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Layer:
    """One layer ``setup()`` considered, in application order.

    Attributes:
        name: The layer's name, such as ``production`` or an addon's name.
        path: The file the layer was loaded from, or ``None`` when it has none.
        found: Whether the layer's file existed.
        settings: The uppercase setting names the layer wrote.
    """

    name: str
    path: str | None
    found: bool
    settings: tuple[str, ...] = field(default_factory=tuple)


class Provenance:
    """The ordered record of layers the most recent ``setup()`` call composed."""

    def __init__(self) -> None:
        self._layers: list[Layer] = []
        self._composed: dict | None = None

    def reset(self) -> None:
        """Clear the record so a second ``setup()`` call replaces it rather than appends."""
        self._layers = []
        self._composed = None

    def add_layer(self, name: str, path: str | None, found: bool, settings) -> None:
        """Append one layer's outcome, in the order ``setup()`` applied it.

        Args:
            name: The layer's name.
            path: The file the layer was loaded from, or ``None``.
            found: Whether the layer's file existed.
            settings: The setting names the layer wrote.
        """
        self._layers.append(
            Layer(name=name, path=path, found=found, settings=tuple(settings))
        )

    def layers(self) -> list[Layer]:
        """Return every layer considered, in application order.

        Returns:
            A copy of the recorded layers.
        """
        return list(self._layers)

    def producer(self, setting: str) -> Layer | None:
        """Return the layer that produced ``setting``'s final resolved value, if any.

        Later layers override earlier ones, so the producer is the *last* layer whose
        settings include this name. A layer is credited when it changed the value, not
        merely when it assigned one.

        Args:
            setting: The setting name to look up.

        Returns:
            The producing layer, or ``None`` when no layer wrote the setting.
        """
        for layer in reversed(self._layers):
            if setting in layer.settings:
                return layer
        return None

    def keep_composed_scope(self, composed: dict) -> None:
        """Keep the scope ``setup()`` composed, to detect later assignments to it.

        Args:
            composed: The uppercase settings as ``setup()`` leaves them. Held in memory only
                for ``changed_after_setup`` and never printed.
        """
        self._composed = composed

    def changed_after_setup(self, setting: str, value, explicitly_set: bool) -> bool:
        """Return whether the portal's settings module changed ``setting`` after ``setup()``.

        A name ``setup()`` did not compose counts as changed when Django holds it as
        explicitly set, because only the settings module can have set it. Any other name is
        compared with what ``setup()`` composed, by value for lists, dictionaries and sets
        and by identity for everything else.

        Args:
            setting: The setting name.
            value: The value Django's settings resolve for it.
            explicitly_set: Whether Django's settings hold the name as explicitly set
                (``settings.is_overridden(setting)``).

        Returns:
            ``False`` when no ``setup()`` has run since the record was last reset.
        """
        if self._composed is None:
            return False
        if setting not in self._composed:
            return explicitly_set

        from .setup import _written_keys

        return bool(_written_keys({setting: self._composed[setting]}, {setting: value}))

    def replace(self, layers) -> None:
        """Restore a previously captured layer list, discarding the current one.

        The composed scope is discarded too: it belongs to a ``setup()`` call whose layers
        are no longer the record.

        Args:
            layers: The layers to restore, in application order.
        """
        self._layers = list(layers)
        self._composed = None


#: One instance per process. A settings module executes once, so ``setup()``
#: mutates this in place.
record = Provenance()

from .setup import setup

__all__ = ["setup"]
