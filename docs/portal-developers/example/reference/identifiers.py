"""The examples of the Identifiers reference page, each with the imports it needs.

A comment naming the entry opens each example, so the page can show one whole.
"""

# ruff: noqa: E402

# normalise_identifier

from fairdm.core.identifiers import normalise_identifier
from fairdm.core.vocabularies import DOI

doi = normalise_identifier(DOI, "https://doi.org/10.1000/xyz123")  # "10.1000/xyz123"

# validate_identifier

from django.core.exceptions import ValidationError

from fairdm.core.identifiers import validate_identifier
from fairdm.core.vocabularies import IGSN

validate_identifier(IGSN, "10273/BGRB5054RX05201")  # a legacy handle passes
try:
    validate_identifier(DOI, "xyz123")
except ValidationError as error:
    refusal = error.messages[0]  # "'xyz123' is not a valid DOI. Expected the form ..."

# resolver_link

from fairdm.core.identifiers import resolver_link

link = resolver_link(DOI, "10.1000/xyz123")  # "https://doi.org/10.1000/xyz123"
no_link = resolver_link(IGSN, "10273/BGRB5054RX05201")  # None

# does_not_resolve

from fairdm.core.identifiers import does_not_resolve


def warn_if_unknown(value):
    return does_not_resolve(DOI, value)
