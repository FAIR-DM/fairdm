"""Views for importing and exporting dataset records, publishing, and package downloads."""

from io import StringIO

from django.http import Http404, JsonResponse
from django.views.generic import View
from django.views.generic.detail import SingleObjectMixin
from django_downloadview import VirtualDownloadView

from fairdm.contrib.import_export.utils import build_metadata
from fairdm.core.models import Dataset

from .definitions import get_definition
from .utils import DataPackage


class DatasetPackageDownloadView(SingleObjectMixin, VirtualDownloadView):
    """Download a dataset and its metadata as a ZIP package."""

    model = Dataset

    def get_file(self):
        """Build the ZIP package for the dataset."""
        return DataPackage(self.get_object(), self.request).build_package()

    def get_basename(self):
        """Name the file after the dataset."""
        return f"{self.get_object()}.zip"

    def get_content_type(self, file):
        """Return the ZIP MIME type."""
        return "application/zip"


class MetadataDownloadView(VirtualDownloadView):
    """Download a dataset's DataCite metadata as XML."""

    def get_file(self):
        """Render the dataset's metadata XML."""
        return StringIO(build_metadata(self.get_object(), self.request))

    def get_basename(self):
        """Name the file after the dataset."""
        return f"{self.get_object()}.xml"


class TableSchemaView(View):
    """Download the Frictionless Table Schema of a type's file, open to everyone."""

    def get(self, request, name):
        """Answer with the type's Table Schema as a JSON file.

        Args:
            request: The request.
            name: The import definition's name, which is the type's model name.

        Returns:
            The JSON document as a download.

        Raises:
            Http404: No import definition has the name.
        """
        definition = get_definition(name)
        if definition is None:
            raise Http404(name)
        response = JsonResponse(
            definition.table_schema().as_frictionless(),
            json_dumps_params={"indent": 2},
        )
        response["Content-Disposition"] = (
            f'attachment; filename="{name}-table-schema.json"'
        )
        return response
