# 5. Shape the forms, tables and filters

A registered type gets a form, a table, a filter set and an administration page without any code of yours, and a class of your own replaces the one that needs more.

This part gives the sediment sample a form with its own layout and the grain size measurement a form, a table, a filter set, an administration page and an API serializer of its own. It builds on the records you added in [part 4](4-add-your-records.md), and it ends with the new form, the table's columns and a working filter in your browser.

## Lay out the form

Create `sediments/forms.py` with these lines:

```{literalinclude} ../example/sediments/forms.py
:language: python
:caption: sediments/forms.py
```

`SedimentSampleForm` draws the name, the dataset and the local ID first, then the core's fields under the legend **Core**, then the location and the status under **Where and in what state**. `clean_core_number()` stores every core number in capitals, so `c-14` and `C-14` name one core. `GrainSizeMeasurementForm` refuses a measurement whose uncertainty is larger than its value, and says `The uncertainty can't be larger than the value.` beside the field. Both build on a base that FairDM provides, so each keeps what every sample or measurement form needs, as the [forms, tables, filters and admin guide](../guides/forms-tables-filters-and-the-admin.md#a-form) describes.

## Shape the table

Create `sediments/tables.py`:

```{literalinclude} ../example/sediments/tables.py
:language: python
:caption: sediments/tables.py
```

`fields` chooses the columns of the grain size listing. The `value` column is renamed **Median grain size**, and `render_value()` shows each result as the measurement writes it, such as `48.25 μm`. The listing adds the latitude and longitude columns itself.

## Add the filters

Create `sediments/filters.py`:

```{literalinclude} ../example/sediments/filters.py
:language: python
:caption: sediments/filters.py
```

The filter set adds three filters to the ones every measurement has. `method` matches the method exactly, whatever its capitals, and `finer_than` and `coarser_than` compare the stored result with a number of micrometres.

## Shape the administration page

Create `sediments/admin.py`:

```{literalinclude} ../example/sediments/admin.py
:language: python
:caption: sediments/admin.py
```

The page adds the method and the value to the list of measurements, lets you filter and search by method, and groups the three result fields under the heading **Grain size** on the form.

## Shape the API result

Create `sediments/serializers.py`:

```{literalinclude} ../example/sediments/serializers.py
:language: python
:caption: sediments/serializers.py
```

The serializer adds `result` to what the API returns for a grain size measurement, the value written as the portal shows it. [The API guide](../guides/the-api.md#a-serializer-of-its-own) describes the serializers FairDM provides.

## Register the classes

Open `sediments/config.py` and replace everything in it with these lines:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
```

A registration names a class of its own in `form_class`, `table_class`, `filterset_class`, `admin_class` or `serializer_class`. The grain size measurement sets `form_fields`, `table_fields` and `filterset_fields` to `None` beside its classes, because a part has a field list or a class and never both. The sample keeps its generated table, filter set and administration page and names only its form, and `serializer_fields` limits what its API returns. The guide explains [how a registration names its classes](../guides/forms-tables-filters-and-the-admin.md#naming-the-classes).

## See the result

These classes change no table, so there is no migration to make.

1. Restart the portal.

   ```bash
   docker compose restart django
   ```

2. Open <http://localhost:8000/collections/samples/sedimentsample/>, select **C-14 at 120 cm**, and select **Edit**.

   The page is headed **Edit details**. Its fields sit under the legends **Core** and **Where and in what state**.

   ```{image} images/5-sample-form.png
   :alt: The sample's edit form, with the core number, depth, collection date and texture under the legend Core, and the location and status under the legend Where and in what state.
   :width: 60%
   ```

3. Replace the core number with `c-14` in lowercase, and select **Save & continue**. The sample's page opens, and the listing of samples shows the core number `C-14`.

4. Open <http://localhost:8000/collections/measurements/grainsizemeasurement/>.

   The table's columns are **Name**, **Sample**, **Latitude**, **Longitude**, **Method** and **Median grain size**, and the row shows `48.25 μm`.

   ```{image} images/5-measurement-table.png
   :alt: The table of grain size measurements, with one row, Median grain size, on the sample C-14 at 120 cm, with the method laser diffraction and the value 48.25 μm.
   :width: 100%
   ```

5. Select **Filters**. The drawer has the filters **Method**, **Finer than (μm)** and **Coarser than (μm)** beside the ones every measurement has. Type `50` in **Coarser than (μm)**, and select **Apply**.

   The table empties and says `No grain size measurements match`, because the one measurement, `48.25 μm`, is finer than 50 micrometres.

   ```{image} images/5-measurement-filtered.png
   :alt: The table of grain size measurements with the filter Coarser than 50 micrometres applied, and no rows left.
   :width: 100%
   ```

6. Open <http://localhost:8000/api/v1/measurements/grain-size-measurements/>. The measurement now has a `result` beside its `value`:

   ```json
   "result": "48.25 μm"
   ```

7. Open <http://localhost:8000/admin/sediments/grainsizemeasurement/add/>. The form groups **Method**, **Value** and **Uncertainty** under the heading **Grain size**.
