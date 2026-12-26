# fairdm-example-schema

A reference schema package for [FairDM](https://github.com/FAIR-DM/fairdm). It holds a snow
sample type, a density measurement type and a page that shows a snow sample's profile.

Install it in a portal and the portal has the types and the page, with nothing named in its
configuration. The package joins the `fairdm.schemas` entry point group in its
`pyproject.toml`, and FairDM finds it when the portal starts.

FairDM's own test suite installs this package and keeps it working. It is an example to copy
from. It is not published to PyPI.
