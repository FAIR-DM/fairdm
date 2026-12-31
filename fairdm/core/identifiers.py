"""The form a record's identifier takes, and whether it resolves at its registry.

``validate_identifier()`` is the one check of an identifier's form. The model, the
forms and any serializer that writes an identifier all call it. It refuses a value in
the wrong form with a message that names the form expected.

Whether a well-formed value resolves is a separate question that only ever produces a
notice. ``does_not_resolve()`` asks ``https://doi.org/`` and says yes only when it
answers that it has no such identifier.
"""

import re
from urllib.parse import quote

import requests
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from literature.validators import validate_doi

from .vocabularies import DOI, IGSN, ISNI, ORCID, ROR

#: The address a DOI, or an IGSN in its DOI form, resolves at.
RESOLVER = "https://doi.org/"

#: Seconds to wait for the resolver. A slow answer is treated as no answer.
LOOKUP_TIMEOUT = 3

#: What an identifier is commonly pasted with in front of it.
DISPLAY_PREFIXES = (
    "https://doi.org/",
    "http://doi.org/",
    "https://dx.doi.org/",
    "http://dx.doi.org/",
    "https://igsn.org/",
    "hdl.handle.net/",
    "doi:",
    "igsn:",
)

#: A legacy IGSN handle, issued before IGSNs became DataCite DOIs in 2023.
LEGACY_IGSN_PATTERN = re.compile(r"^10273/\S+$")

#: An ORCID iD: four groups of four characters, the last of which may be ``X``.
ORCID_PATTERN = r"^\d{4}-\d{4}-\d{4}-\d{3}[0-9X]$"

#: An ISNI: sixteen characters, the last of which may be ``X``, in one run or in groups of four.
ISNI_PATTERN = r"^(\d{4} ?){3}\d{3}[0-9X]$"

ORCID_MESSAGE = _(
    "'%(value)s' is not a valid ORCID iD. Expected the form 0000-0000-0000-0000, "
    "with an X allowed as the last character."
)
ISNI_MESSAGE = _(
    "'%(value)s' is not a valid ISNI. Expected 16 digits, the last of which may be "
    "an X, for example 0000 0001 2281 955X."
)
CHECK_DIGIT_MESSAGE = _(
    "'%(value)s' has a wrong check digit, so it is not a registered identifier. "
    "Check it for a mistyped character."
)
DOI_MESSAGE = _(
    "'%(value)s' is not a valid DOI. Expected the form 10.<registrant>/<suffix>, "
    "for example 10.1000/xyz123."
)
IGSN_MESSAGE = _(
    "'%(value)s' is not a valid IGSN. Expected a DataCite DOI in the form "
    "10.<registrant>/<suffix> (for example 10.60516/AU1101) or a legacy IGSN handle "
    "in the form 10273/<suffix> (for example 10273/BGRB5054RX05201)."
)


def normalise_identifier(type_id, value):
    """Remove the prefix a DOI, an IGSN or a ROR ID is commonly pasted with.

    Args:
        type_id: The address of the identifier's type.
        value: The identifier as entered.

    Returns:
        The bare identifier, or the value unchanged for any other type.
    """
    if type_id == ROR:
        return re.sub(
            r"^(?:https?://)?(?:www\.)?ror\.org/", "", value.strip(), flags=re.I
        )
    if type_id not in (DOI, IGSN):
        return value
    value = value.strip()
    for prefix in DISPLAY_PREFIXES:
        if value.lower().startswith(prefix):
            return value[len(prefix) :]
    return value


def has_valid_check_digit(value):
    """Check the last character of an ORCID iD or an ISNI against the rest.

    Both end in a check digit worked out with ISO 7064 MOD 11-2.

    Args:
        value: The identifier, with any hyphens or spaces between its groups.

    Returns:
        True when the last character, ``X`` standing for 10, is the check digit of the
        fifteen before it.
    """
    characters = value.replace("-", "").replace(" ", "")
    total = 0
    for digit in characters[:-1]:
        total = (total + int(digit)) * 2
    check = (12 - total % 11) % 11
    return characters[-1] == ("X" if check == 10 else str(check))


def validate_person_identifier(type_id, value):
    """Refuse an ORCID iD or an ISNI in the wrong form or with a wrong check digit.

    Args:
        type_id: ``ORCID`` or ``ISNI``.
        value: The identifier.

    Raises:
        ValidationError: The form is wrong, or the check digit does not match.
    """
    pattern, message, code = (
        (ORCID_PATTERN, ORCID_MESSAGE, "invalid_orcid")
        if type_id == ORCID
        else (ISNI_PATTERN, ISNI_MESSAGE, "invalid_isni")
    )
    params = {"value": value}
    if not re.match(pattern, value):
        raise ValidationError(message, code=code, params=params)
    if not has_valid_check_digit(value):
        raise ValidationError(CHECK_DIGIT_MESSAGE, code=code, params=params)


def validate_identifier(type_id, value):
    """Refuse a value that does not have the form its scheme defines.

    A scheme this module knows no form for accepts any value.

    Args:
        type_id: The address of the identifier's type.
        value: The identifier, already normalised.

    Raises:
        ValidationError: The value is not a DOI, or an IGSN in either of its forms, or
            an ORCID iD or an ISNI in its form with its check digit.
    """
    if type_id in (ORCID, ISNI):
        validate_person_identifier(type_id, value)
        return
    if type_id not in (DOI, IGSN):
        return
    params = {"value": value}
    try:
        validate_doi(value)
    except ValidationError:
        if type_id == DOI:
            raise ValidationError(
                DOI_MESSAGE, code="invalid_doi", params=params
            ) from None
        if not LEGACY_IGSN_PATTERN.match(value):
            raise ValidationError(
                IGSN_MESSAGE, code="invalid_igsn", params=params
            ) from None


def resolver_link(type_id, value):
    """Give the address a DOI, or an IGSN in its DOI form, resolves at.

    Args:
        type_id: The address of the identifier's type.
        value: The identifier.

    Returns:
        The address at ``https://doi.org/`` with the identifier encoded, or ``None``
        for any other type and for a legacy IGSN handle, which does not resolve there.
    """
    if type_id not in (DOI, IGSN) or not str(value).startswith("10."):
        return None
    return f"{RESOLVER}{quote(str(value), safe='/')}"


def does_not_resolve(type_id, value):
    """Ask the resolver whether it has no such identifier.

    Only an answer of "not found" counts. A network failure, a timeout and any other
    answer say nothing, because a resolver out of reach is not a mistake in the
    identifier. Nothing but ``https://doi.org/`` is ever requested, and the redirect a
    found identifier answers with is not followed.

    Args:
        type_id: The address of the identifier's type.
        value: The identifier, already checked for its form.

    Returns:
        ``True`` when the resolver says it has no such identifier.
    """
    address = resolver_link(type_id, value)
    if address is None:
        return False
    try:
        response = requests.head(address, allow_redirects=False, timeout=LOOKUP_TIMEOUT)
    except requests.RequestException:
        return False
    return response.status_code == requests.codes.not_found
