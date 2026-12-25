# 4. Add your records

Every sample belongs to a dataset, every dataset to a project, and a portal shows each record in a listing, on a page of its own and in its API.

This part adds a project, a dataset, a sediment sample and a grain size measurement in the portal's administration interface. It builds on the two types you registered in [part 3](3-add-a-measurement-type.md), and it ends with the records in all three places, with no page written by you.

## Sign in

1. Open <http://localhost:8000/account-center/login/>.
2. Enter `data.curator@example.com` and the password `password`, and select **Sign In**.
3. Open <http://localhost:8000/admin/>.

The page is headed **Portal Administration**. It has a group headed **SEDIMENT CORES** that lists **Grain size measurements** and **Sediment samples**, the two types you registered.

```{image} images/4-admin-sediment-cores.png
:alt: The administration page's group headed SEDIMENT CORES, with the links Grain size measurements and Sediment samples.
:width: 50%
```

## Add a project and dataset

1. In the **PROJECT** group, select **Add** beside **Projects**.
2. In **Name**, type `Lake Sediment Study`.
3. Select the **Access & Visibility** heading to open it, and set **Visibility** to **Public**. Select **Save**. The list of projects opens and shows **Lake Sediment Study**, with **Public** in the **Visibility** column.
4. In the **DATASET** group, select **Add** beside **Datasets**.
5. In **Name**, type `Core C-14 survey`. In **Project**, choose **Lake Sediment Study**.
6. Set **Visibility** to **Public** and tick **Published**. Select **Save**.

The list of datasets opens and shows **Core C-14 survey**. Anyone may see a sample or measurement only when its dataset is public and published and its project is public, which is [how a portal decides who sees a record](../../users/explanation/record-access.md).

## Add the sample

1. In the **SEDIMENT CORES** group, select **Add** beside **Sediment samples**.
2. In **Name**, type `C-14 at 120 cm`. In **Dataset**, choose **Core C-14 survey**.
3. In **Core number**, type `C-14`. In **Depth**, type `1.2`, and leave the unit as **meter**. In **Collected on**, type `2026-08-14`. In **Texture**, choose **Silt**.
4. Select **Save**.

The list of samples opens. It shows **C-14 at 120 cm**.

## Add the measurement

1. In the **SEDIMENT CORES** group, select **Add** beside **Grain size measurements**.
2. In **Name**, type `Median grain size`. In **Sample**, choose **C-14 at 120 cm**. In **Dataset**, choose **Core C-14 survey**.
3. In **Method**, type `laser diffraction`. In **Value**, type `48.25`, and leave the unit as **micrometer**.
4. Select **Save**.

The list of measurements opens. It shows **Median grain size**.

## See the listings

Open <http://localhost:8000/collections/samples/sedimentsample/>. The page has a table with one row, **C-14 at 120 cm**. Its **Core number**, **Depth** and **Texture** columns show `C-14`, `1.20 m` and `Silt`.

```{image} images/4-sample-listing.png
:alt: The table of sediment samples, with one row, C-14 at 120 cm, showing the core number C-14, the depth 1.20 m and the texture Silt.
:width: 100%
```

Open <http://localhost:8000/collections/measurements/grainsizemeasurement/>. The page has a table with one row, **Median grain size**. It names the sample **C-14 at 120 cm**, with the method `laser diffraction` and the value `48.25 μm`.

```{image} images/4-measurement-listing.png
:alt: The table of grain size measurements, with one row, Median grain size, on the sample C-14 at 120 cm, with the method laser diffraction and the value 48.25 μm.
:width: 100%
```

## Open the sample's page

1. In the listing of samples, select **C-14 at 120 cm**. The sample's own page opens.

   ```{image} images/4-sample-page.png
   :alt: The page of the sample C-14 at 120 cm, with the badge Sediment sample, the dataset Core C-14 survey and the count of one measurement.
   :width: 100%
   ```

2. Select **Measurements**.

The tab shows the one grain size measurement, **Median grain size**, with the value `48.25 μm`.

```{image} images/4-sample-measurements.png
:alt: The Measurements tab of the sample, with one row, Median grain size, in the dataset Core C-14 survey, with the method laser diffraction and the value 48.25 μm.
:width: 100%
```

## Read the API

Open <http://localhost:8000/api/v1/samples/sediment-samples/>. The page shows the API's answer, with `"count": 1` near the top.

```{image} images/4-api-sediment-samples.png
:alt: The API's list of sediment samples, with the count 1 and the first result's address, name, status, dataset, depth and other fields.
:width: 100%
```

The one result holds these fields, among the ones every sample has:

```json
"core_number": "C-14",
"depth": {
    "value": 1.2,
    "unit": "meter"
},
"collected_on": "2026-08-14",
"texture": "Silt"
```

Open <http://localhost:8000/api/v1/measurements/grain-size-measurements/>. Its one result holds the measurement:

```json
"name": "Median grain size",
"method": "laser diffraction",
"value": {
    "value": 48.25,
    "unit": "micrometer"
}
```

The API serves projects, datasets and people too, at [the addresses in its reference](../../framework/reference/rest-api.md), and <http://localhost:8000/api/v1/docs/> describes each of them, your two types included.

## What you have built

You have a portal with a sediment sample type and a grain size measurement type, holding one record of each. The two classes in `sediments/config.py` gave each type [a listing, a form, a filter set, an administration page and an API address](../guides/registering-a-type.md#what-it-produces).

[Part 5](5-shape-the-forms-tables-and-filters.md) replaces the generated form, table and filters with ones of your own. To describe your own community's samples instead of sediments, [add a sample type](../guides/sample-types.md) and [add a measurement type](../guides/measurement-types.md) with the fields your research needs.

The portal you built runs on the development image. To work on it day to day, [develop a portal on the development image](../guides/developing-and-testing.md#running-the-portal), and before you share it, [test it with FairDM factories](../guides/developing-and-testing.md#tests).
