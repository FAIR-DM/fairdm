"""The start-up report of where every registered plugin attached."""

from __future__ import annotations

from django.core import checks

from .registration import registry

PLUGIN_REPORT_TAG = "plugin_report"


def report_messages() -> list[checks.Info]:
    """Describe where each registered plugin attached and which could not.

    Returns:
        An information message listing the attachments, and one naming each model with
        no attachment point, so its plugins are never served.
    """
    attached = []
    unattached = []
    for entry in registry.attachments():
        names = ", ".join(entry.plugins)
        if entry.address is None:
            unattached.append(f"  {entry.model.__name__}: {names}. {entry.problem}.")
        else:
            attached.append(f"  {entry.model.__name__} at {entry.address}: {names}")

    messages = []
    if attached:
        messages.append(
            checks.Info(
                "Plugins attached to each model:\n" + "\n".join(attached),
                id="fairdm.I400",
            )
        )
    if unattached:
        messages.append(
            checks.Info(
                "Plugins registered against a model with no attachment point, "
                "which are never served:\n" + "\n".join(unattached),
                id="fairdm.I401",
            )
        )
    return messages


@checks.register(PLUGIN_REPORT_TAG)
def check_plugin_report(app_configs, **kwargs):
    """Report where every registered plugin attached, as information.

    Args:
        app_configs: The apps being checked, which the report ignores.
        **kwargs: The rest of Django's check arguments.

    Returns:
        The messages of :func:`report_messages`.
    """
    return report_messages()
