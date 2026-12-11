"""Serve every registered format from a record's own API address.

``/api/v1/datasets/<uuid>/?format=datacite`` and the same address asked with
``Accept: application/vnd.datacite.datacite+json`` answer alike. ``&download=1`` adds a
``Content-Disposition`` header so the browser saves the file.
"""

from __future__ import annotations

import json

from django.utils.http import content_disposition_header
from rest_framework.renderers import BaseRenderer
from rest_framework.response import Response

from . import registry
from .exporters import datacite_xml


class FormatRenderer(BaseRenderer):
    """Base for the renderers built from the format registry."""

    record_format: registry.RecordFormat
    charset = "utf-8"

    def render(self, data, accepted_media_type=None, renderer_context=None):
        if isinstance(data, str):
            return data.encode()
        if self.record_format.language == "xml":
            if isinstance(data, dict) and "titles" in data:
                return datacite_xml(data).encode()
            detail = (data or {}).get("detail", "") if isinstance(data, dict) else ""
            return f'<?xml version="1.0" encoding="UTF-8"?>\n<error>{detail}</error>\n'.encode()
        return json.dumps(data, indent=2, ensure_ascii=False, default=str).encode()


def renderer_for(fmt):
    return type(
        f"{fmt.key.title().replace('-', '')}Renderer",
        (FormatRenderer,),
        {"media_type": fmt.media_type, "format": fmt.key, "record_format": fmt},
    )


def format_renderers():
    """One renderer per format the API builds itself (not plain JSON, not citations)."""
    return [
        renderer_for(f)
        for f in registry.FORMATS
        if f.group == "metadata" and f.export is not None
    ]


class RecordFormatsMixin:
    """Let a viewset's single-record address answer in every registered format."""

    def get_renderers(self):
        renderers = super().get_renderers()
        if getattr(self, "action", None) == "retrieve":
            renderers += [r() for r in format_renderers()]
        return renderers

    def retrieve(self, request, *args, **kwargs):
        renderer = getattr(request, "accepted_renderer", None)
        fmt = getattr(renderer, "record_format", None)
        if fmt is None:
            response = super().retrieve(request, *args, **kwargs)
            if request.query_params.get("download"):
                instance = self.get_object()
                response["Content-Disposition"] = content_disposition_header(
                    True, f"{instance.uuid}.json"
                )
            return response
        instance = self.get_object()
        kind = registry.record_kind(instance)
        if kind not in fmt.kinds:
            return Response({"detail": f"{fmt.label} is not available for a {kind}."}, status=406)
        response = Response(fmt.export(instance, request))
        if request.query_params.get("download"):
            response["Content-Disposition"] = content_disposition_header(
                True, f"{instance.uuid}.{fmt.extension}"
            )
        return response
