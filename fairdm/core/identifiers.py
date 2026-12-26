"""The form each kind of record identifier takes, and whether it resolves at its registry.

One validator per identifier scheme, shared by the model, the forms and the API serializers.
A value is checked for its form and refused with a message naming the form expected. Whether a
well-formed value resolves is a separate question that only ever produces a notice: the lookup
asks ``https://doi.org/`` and says so only when it answers that it has no such identifier.
"""

import re
from urllib.parse import quote

import requests
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from literature.validators import validate_doi

from .vocabularies import DOI, IGSN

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
    """Remove the prefix a DOI or an IGSN is commonly pasted with.

    Args:
        type_id: The address of the identifier's type.
        value: The identifier as entered.

    Returns:
        The bare identifier, or the value unchanged for any other type.
    """
    if type_id not in (DOI, IGSN):
        return value
    value = value.strip()
    for prefix in DISPLAY_PREFIXES:
        if value.lower().startswith(prefix):
            return value[len(prefix) :]
    return value


def is_doi_form(value):
    """Say whether a value has the form ``10.<registrant>/<suffix>``."""
    try:
        validate_doi(value)
    except ValidationError:
        return False
    return True


def is_legacy_igsn(value):
    """Say whether a value is a legacy IGSN handle, ``10273/<suffix>``."""
    return bool(LEGACY_IGSN_PATTERN.match(value))


def validate_identifier(type_id, value):
    """Refuse a value that does not have the form its scheme defines.

    A scheme this module knows no form for accepts any value.

    Args:
        type_id: The address of the identifier's type.
        value: The identifier, already normalised.

    Raises:
        ValidationError: The value is not a DOI, or an IGSN in either of its forms.
    """
    params = {"value": value}
    if type_id == DOI and not is_doi_form(value):
        raise ValidationError(DOI_MESSAGE, code="invalid_doi", params=params)
    if type_id == IGSN and not (is_doi_form(value) or is_legacy_igsn(value)):
        raise ValidationError(IGSN_MESSAGE, code="invalid_igsn", params=params)


def resolver_link(type_id, value):
    """Give the address a DOI, or an IGSN in its DOI form, resolves at.

    Args:
        type_id: The address of the identifier's type.
        value: The identifier.

    Returns:
        The address at ``https://doi.org/`` with the identifier encoded, or ``None`` for any
        other type and for a legacy IGSN handle, which does not resolve there.
    """
    if type_id not in (DOI, IGSN) or not str(value).startswith("10."):
        return None
    return f"{RESOLVER}{quote(str(value), safe='/')}"


def does_not_resolve(type_id, value):
    """Ask the resolver whether it has no such identifier.

    Only an answer of "not found" counts. A network failure, a timeout and any other answer say
    nothing, because the resolver being out of reach is not a mistake in the identifier. Nothing
    but ``https://doi.org/`` is ever requested, and the redirect a found identifier answers
    with is not followed.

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
