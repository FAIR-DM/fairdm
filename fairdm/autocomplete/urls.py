"""URL configuration for autocomplete app."""

from django.urls import path

from .views import (
    PROFILE,
    RECORD_VIEWS,
    SCOPES,
    TAG_SCOPES,
    OrganizationAutocompleteView,
    PersonAutocompleteView,
    PublicationAutocompleteView,
    RorAutocompleteView,
    TagAutocompleteView,
)

app_name = "autocomplete"

urlpatterns = []

for _kind, _view in RECORD_VIEWS.items():
    for _scope in (*SCOPES, PROFILE):
        urlpatterns.append(
            path(
                f"records/{_kind}/{_scope}/",
                _view.for_scope(_scope).as_view(),
                name=f"{_kind}-{_scope}",
            )
        )

#: The views behind the person and organization fields, at their public scope.
CONTRIBUTOR_VIEWS = {
    "person": PersonAutocompleteView,
    "organization": OrganizationAutocompleteView,
}

urlpatterns += [
    path(f"records/{kind}/", view.for_scope("public").as_view(), name=f"{kind}-public")
    for kind, view in CONTRIBUTOR_VIEWS.items()
]

# The organizations a person may edit, for a field that places one organization under another.
urlpatterns.append(
    path(
        "records/organization/edit/",
        OrganizationAutocompleteView.for_scope("edit").as_view(),
        name="organization-edit",
    )
)

urlpatterns.append(
    path("publication/", PublicationAutocompleteView.as_view(), name="publication")
)

for _scope in TAG_SCOPES:
    urlpatterns.append(
        path(
            f"tags/{_scope}/",
            TagAutocompleteView.for_scope(_scope).as_view(),
            name=f"tag-{_scope}",
        )
    )

urlpatterns.append(path("ror/", RorAutocompleteView.as_view(), name="ror"))
