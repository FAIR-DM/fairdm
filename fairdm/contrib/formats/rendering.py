"""Serve a record's metadata formats from its API address."""

from django.utils.http import content_disposition_header
from django.utils.translation import gettext_lazy as _
from rest_framework.exceptions import NotAcceptable
from rest_framework.renderers import BaseRenderer
from rest_framework.settings import api_settings

from fairdm.contrib.formats.registry import (
    KIND_NAMES,
    MetadataFormat,
    formats,
    kind_of,
)
from fairdm.core.citation import file_stem


class FormatNotAvailable(NotAcceptable):
    """The record's kind has no such format, answered 406 naming both."""

    def __init__(self, metadata_format: MetadataFormat, kind: str):
        """Say which format the kind lacks.

        Args:
            metadata_format: The format that was asked for.
            kind: The record's kind.
        """
        super().__init__(
            _("A %(kind)s has no %(format)s format.")
            % {"kind": KIND_NAMES.get(kind, kind), "format": metadata_format.key}
        )


class FormatRenderer(BaseRenderer):
    """Gives a record in one metadata format, written by the format's writer.

    The renderer labels the text with the format's media type, so the key in
    ``?format=`` and the media type in ``Accept`` find it. The media type is the bare
    one: a request that names the format's profile matches it too.

    Attributes:
        metadata_format: The format this renderer gives.
    """

    def __init__(self, metadata_format: MetadataFormat):
        """Make the renderer for one format.

        Args:
            metadata_format: The format to give; it must have a writer.
        """
        self.metadata_format = metadata_format
        self.media_type = metadata_format.media_type
        self.format = metadata_format.key

    def render(self, data, accepted_media_type=None, renderer_context=None):
        """Write the record the view found in this renderer's format.

        Args:
            data: The record as the API serializes it; unused, the writer reads the
                record the view found.
            accepted_media_type: Unused.
            renderer_context: The view and request the answer is for.

        Returns:
            The text the format's writer makes.
        """
        view = renderer_context["view"]
        return self.metadata_format.writer(view.record, view.request)


class FormatsViewSetMixin:
    """Lets a record's API address answer in every metadata format its kind has.

    The formats are the renderers of the retrieve action only, so a list answers JSON
    alone. The ``json`` format is the API's own JSON renderer and adds none. Add the
    mixin to a viewset before ``ModelViewSet`` in its bases.
    """

    def get_renderers(self):
        """Add a renderer for each format that has a writer, for one record.

        Returns:
            The viewset's renderers, and for the retrieve action one per format after
            them.
        """
        renderers = super().get_renderers()
        if self.action != "retrieve":
            return renderers
        return [
            *renderers,
            *(FormatRenderer(f) for f in formats.by_key.values() if f.writer),
        ]

    def get_object(self):
        """Find the record, and refuse a format its kind lacks.

        Returns:
            The record, also held as ``record`` for the renderer to write.

        Raises:
            FormatNotAvailable: The format asked for is not one the record's kind has.
        """
        self.record = super().get_object()
        renderer = self.request.accepted_renderer
        if isinstance(renderer, FormatRenderer):
            kind = kind_of(self.record)
            if kind not in renderer.metadata_format.kinds:
                raise FormatNotAvailable(renderer.metadata_format, kind)
        return self.record

    def finalize_response(self, request, response, *args, **kwargs):
        """Make the answer an attachment named after the record when ``download=1``.

        Args:
            request: The request.
            response: The response the action made.
            *args: Positional URL arguments.
            **kwargs: Keyword URL arguments.

        Returns:
            The response, with ``Content-Disposition`` set for a download of a record.
        """
        response = super().finalize_response(request, response, *args, **kwargs)
        chosen = formats.get(getattr(request.accepted_renderer, "format", ""))
        if (
            self.action == "retrieve"
            and response.status_code == 200
            and chosen
            and request.query_params.get("download") == "1"
        ):
            stem = file_stem(self.record.name, str(self.record.uuid))
            response["Content-Disposition"] = content_disposition_header(
                True, f"{stem}.{chosen.extension}"
            )
        return response

    def handle_exception(self, exc):
        """Answer an error in JSON, whatever format the request asked for.

        Args:
            exc: The exception the view raised.

        Returns:
            The error response.
        """
        if isinstance(getattr(self.request, "accepted_renderer", None), FormatRenderer):
            renderer = api_settings.DEFAULT_RENDERER_CLASSES[0]()
            self.request.accepted_renderer = renderer
            self.request.accepted_media_type = renderer.media_type
        return super().handle_exception(exc)
