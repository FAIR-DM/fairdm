# Browse your records

Registering a type gave it a listing, a page for each record and an address in the API. Your records appear in all three, and you wrote no page of your own.

## The sample listing

1. Open <http://localhost:8000/collections/samples/rocksample/>. The page is headed **Rock Samples** and has a table with one row, **Granite G-1**. Its **Rock type**, **Collection date** and **Weight grams** columns show `Igneous`, `2026-10-01` and `512.5`.
2. Select **Granite G-1**.

The sample's own page opens. Under **Measurements** it shows the value `2.65` and the type **Density Measurement**.

## The measurement listing

Open <http://localhost:8000/collections/measurements/densitymeasurement/>.

The page is headed **Density Measurements** and has a table with one row, **Bulk density**. It names the sample **Granite G-1**, and its **Value**, **Uncertainty** and **Method** columns show `2.65`, `0.05` and `Archimedes`.

## The API

1. Open <http://localhost:8000/api/v1/samples/rock-samples/>. The page is headed **Rock Sample List** and shows the API's answer, with `"count": 1` near the top.
2. Find `"rock_type": "Igneous"`, `"collection_date": "2026-10-01"` and `"weight_grams": 512.5` in the one result. They sit among the fields every sample has.
3. Open <http://localhost:8000/api/v1/measurements/density-measurements/>.

The answer holds the measurement, with `"value": 2.65`, `"uncertainty": 0.05` and `"method": "Archimedes"`. The API serves projects, datasets and people too, at [the addresses in its reference](../../framework/reference/rest-api.md), and <http://localhost:8000/api/v1/docs/> describes each of them, your two types included.

## What you have built

You have a portal with a rock sample type and a density measurement type, holding one record of each. The two classes in `rocks/config.py` gave each type [a listing, a form, a filter set, an administration page and an API address](../../framework/explanation/what-registering-a-type-produces.md).

To describe your own community's samples, [add a sample type](../guides/sample-and-measurement-types.md#a-sample-type) and [add a measurement type](../guides/sample-and-measurement-types.md#a-measurement-type) with the fields your research needs. You can then [customise a sample form](../how-to/forms-filters-and-the-api/customise-a-sample-form.md), [add a filter to a sample type](../how-to/forms-filters-and-the-api/add-a-filter-to-a-sample-type.md) and [search a registered type by more than its name](../how-to/your-data-model/search-a-registered-type-by-more-than-its-name.md).

The portal you built runs on the development image without a background worker. To work on it day to day, [develop a portal on the development image](../how-to/development-and-testing/develop-a-portal-on-the-development-image.md), and before you share it, [test it with FairDM factories](../how-to/development-and-testing/test-a-portal-with-fairdm-factories.md). When it is ready, [deploy it in a container](../how-to/settings-and-deployment/deploy-a-portal-in-a-container.md).
