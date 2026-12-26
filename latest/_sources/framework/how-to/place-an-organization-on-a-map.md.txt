# Place an organization on a map

An organization's page shows a map once the organization has a point. A portal that edits organizations through a form of its own has to ask for that point itself.

You add a location field to such a form and place one organization from code. It builds on [Locations](../guides/locations.md#organizations-on-a-map), which explains how an organization holds its point and how the form field reads it. The example is the sediment cores portal, which keeps a form for the repositories that store its cores.

## Add the form

1. Declare a `LocationField` on the form with `full=False`, which asks for a latitude and a longitude only, and list `location` in the form's fields.

2. Keep the point of the cleaned value. The model field takes a point, and the form field cleans to a `Location`:

   ```{literalinclude} ../example/cores/forms.py
   :language: python
   :caption: cores/forms.py
   ```

3. Give the form to the view that edits a repository as its `form_class`.

## Place one from code

1. Assign a point and save. A point is longitude first:

   ```pycon
   >>> from django.contrib.gis.geos import Point
   >>> organization.location = Point(8.4115, 49.0094, srid=4326)
   >>> organization.save()
   ```

## The result

The form asks for a latitude and a longitude in signed decimal degrees, WGS 84. Leaving both empty gives the organization no point, and one coordinate without the other is refused with `Enter both coordinates, or neither.` The organization's page shows a map with the point marked when it has a point, and no map when it doesn't.

Two organizations at the same coordinates each hold their own point, so moving one leaves the other where it was. FairDM's own organization profile form already asks for **Coordinates** this way. An organization created or updated from ROR takes the coordinates ROR publishes, and one for which ROR gives none keeps the point it had.

Organizations can be [searched by place](../guides/locations.md#finding-records-by-place), and the input follows the rules of the [location field](../reference/location.md).
