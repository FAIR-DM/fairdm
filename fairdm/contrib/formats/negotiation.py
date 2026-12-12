"""Send a program that asks a record's page for a format to the format's address."""

from django.http import HttpResponseRedirect
from django.utils.cache import patch_vary_headers

from fairdm.contrib.formats.addresses import format_address
from fairdm.contrib.formats.registry import formats
from fairdm.views.permalink import get_permalink

PAGE_TYPES = ("text/html", "application/xhtml+xml")


class SeeOther(HttpResponseRedirect):
    """A redirect that tells the program to ask the other address with a GET."""

    status_code = 303


def link_header(entries, permalink) -> str:
    """Write the ``Link`` header value for a record's formats.

    Args:
        entries: The ``format_links`` the page offers, each with ``href``, ``type`` and
            ``profile``.
        permalink: The record's permanent address.

    Returns:
        One ``describedby`` entry per format and a ``cite-as`` entry for the permalink.
    """
    values = []
    for entry in entries:
        value = f'<{entry["href"]}>; rel="describedby"; type="{entry["type"]}"'
        if entry["profile"]:
            value += f'; profile="{entry["profile"]}"'
        values.append(value)
    values.append(f'<{permalink}>; rel="cite-as"')
    return ", ".join(values)


class FormatRedirectMixin:
    """Lets a record's overview page send programs to the record's formats.

    A request with ``?format=<key>``, or with an ``Accept`` that names a format's
    media type and does not name HTML, is answered 303 with the format's address. Any
    other request gets the page. Every answer varies on ``Accept``, and the page's
    answer lists every format in its ``Link`` header and in ``format_links`` for the
    template's ``<link>`` elements.

    List the mixin before the overview view in a class's bases. The choice is made in
    ``get()``, which runs after the permission check, so a stranger asking for a
    private record's format gets what the page gives.
    """

    def get_requested_format(self):
        """Find the format the request asks the page for.

        Returns:
            The format, or ``None`` when the request wants the page, names no format of
            the record's kind, or names one the record has no address for.
        """
        record = self.base_object
        have = {f.key: f for f in formats.for_record(record)}
        key = self.request.GET.get("format")
        if key is not None:
            chosen = have.get(key)
        else:
            chosen = self.get_format_accepted(have.values())
        if chosen is not None and format_address(record, chosen):
            return chosen
        return None

    def get_format_accepted(self, available):
        """Find the format an ``Accept`` header names when it does not name HTML.

        Args:
            available: The formats the record has.

        Returns:
            The most preferred format named, or ``None`` when the header names HTML, names
            no format or is absent.
        """
        names = [
            f"{t.main_type}/{t.sub_type}"
            for t in self.request.accepted_types
            if t.quality > 0
        ]
        if any(name in PAGE_TYPES for name in names):
            return None
        by_type = {f.media_type: f for f in available}
        return next((by_type[n] for n in names if n in by_type), None)

    def get_format_links(self):
        """List the formats the record has, with their addresses.

        Returns:
            A dict per format with its ``key``, ``name``, ``href``, ``type`` and
            ``profile``; formats the record has no address for are left out.
        """
        record = self.base_object
        links = []
        for metadata_format in formats.for_record(record):
            href = format_address(record, metadata_format)
            if href:
                links.append(
                    {
                        "key": metadata_format.key,
                        "name": metadata_format.name,
                        "href": href,
                        "type": metadata_format.media_type,
                        "profile": metadata_format.profile,
                    }
                )
        return links

    def get_context_data(self, **kwargs):
        """Add the formats' addresses for the page's head."""
        context = super().get_context_data(**kwargs)
        context["format_links"] = self.get_format_links()
        return context

    def get(self, request, *args, **kwargs):
        """Send the request to a format's address, or answer with the page.

        Args:
            request: The request.
            *args: Positional URL arguments.
            **kwargs: Keyword URL arguments.

        Returns:
            A 303 to the format, or the page with its ``Link`` header.
        """
        chosen = self.get_requested_format()
        if chosen is not None:
            response = SeeOther(format_address(self.base_object, chosen))
        else:
            response = super().get(request, *args, **kwargs)
            response["Link"] = link_header(
                self.get_format_links(), get_permalink(self.base_object, request)
            )
        patch_vary_headers(response, ("Accept",))
        return response
