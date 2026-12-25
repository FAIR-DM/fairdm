"""Settings for the sediment cores portal with the loans addon installed."""

import fairdm

fairdm.setup(apps=["sediments"], addons=["loans"])
