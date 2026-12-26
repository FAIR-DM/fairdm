"""Examples for the profile forms reference page."""


def configured_forms():
    """Read the form that edits each kind of contributor."""
    from django.conf import settings

    return settings.FAIRDM_PROFILE_FORMS["person"]
    # "fairdm.contrib.contributors.forms.profile.PersonProfileForm"


def shipped_person_form():
    """Read the form the editing page uses for a kind the setting leaves out."""
    from fairdm.contrib.contributors.plugins.update import Update

    return Update.shipped_forms["person"]  # PersonProfileForm


def check_a_link():
    """Pass one link through the validator every profile link passes."""
    from django.core.exceptions import ValidationError

    from fairdm.contrib.contributors.forms.profile import MAX_LINKS, link_validator

    link_validator()("https://orcid.org/0000-0002-1825-0097")  # accepted
    try:
        link_validator()("http://orcid.org/0000-0002-1825-0097")
    except ValidationError as error:
        return MAX_LINKS, error.code  # 3, "insecure"


def clean_lines():
    """Clean three lines typed into a lines field, one of them twice."""
    from fairdm.contrib.contributors.forms.profile import LinesField

    return LinesField(required=False).clean(
        " Ada Lovelace \n\nA. Lovelace\nAda Lovelace"
    )
    # ["Ada Lovelace", "A. Lovelace"]


def person_sections():
    """List the headings of the sections of the person form."""
    from fairdm.contrib.contributors.forms.profile import PersonProfileForm

    return [
        str(heading) if heading else None
        for heading, rows in PersonProfileForm.sections
    ]
    # [None, "About you"]


def insecure_link(ada):
    """Submit a person form with a link that is not an https address."""
    from fairdm.contrib.contributors.forms.profile import PersonProfileForm

    form = PersonProfileForm(
        {
            "first_name": "Ada",
            "last_name": "Lovelace",
            "name": "Ada Lovelace",
            "lang": ["en", "de", "en"],
            "links": "http://example.org/ada",
        },
        instance=ada,
    )
    form.is_valid()  # False
    return form.errors["links"]
    # ["“http://example.org/ada” is not valid. Use the https:// address. ..."]


def website_and_links(gfz):
    """Submit an organization form with a website that is also among the links."""
    from fairdm.contrib.contributors.forms.profile import OrganizationProfileForm

    form = OrganizationProfileForm(
        {
            "name": gfz.name,
            "website": "https://gfz.de",
            "links": "https://gfz.de\nhttps://ror.org/04aj4c181",
        },
        instance=gfz,
    )
    form.is_valid()  # True
    return form.cleaned_data["links"]  # ["https://gfz.de", "https://ror.org/04aj4c181"]
