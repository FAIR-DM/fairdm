"""URL routes for the dataset list and create pages."""

from django.urls import path

from .views import DatasetCreateView, DatasetListView

# A dataset's own pages are mounted with every other record type's, after these, so `create`
# is never read as a `uuid`.
urlpatterns = [
    path("datasets/", DatasetListView.as_view(), name="dataset-list"),
    path("datasets/create/", DatasetCreateView.as_view(), name="dataset-create"),
]
