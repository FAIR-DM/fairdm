"""URL routes for the project list and create pages."""

from django.urls import path

from .views import ProjectCreateView, ProjectListView

# A project's own pages are mounted with every other record type's, after these, so `create`
# is never read as a `uuid`.
urlpatterns = [
    path("projects/", ProjectListView.as_view(), name="project-list"),
    path("projects/create/", ProjectCreateView.as_view(), name="project-create"),
]
