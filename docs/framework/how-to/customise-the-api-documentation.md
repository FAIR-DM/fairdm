# Customise the API documentation

The API documentation at `/api/v1/docs/` is generated from the routes the portal runs, so it can say what the portal's API is for and who stands behind each type. A portal sets that text itself.

You change the documentation's title, introduction and version, and the words that describe each sample or measurement type. It builds on [The REST API](../guides/the-rest-api.md#the-documentation), which explains how the schema is generated and how `under_heading` groups a viewset. A type's description comes from its registration, as [Registering a type](../../portal-developers/guides/registering-a-type.md) shows, and [people who read the API documentation](../../users/reference/api-endpoints.md) see the result on one screen.

## Change the title and introduction

1. After `fairdm.setup()` in the settings module, assign items of `SPECTACULAR_SETTINGS`:

   ```{literalinclude} ../example/portal/api_documentation.py
   :language: python
   :caption: settings.py, after fairdm.setup()
   :start-at: SPECTACULAR_SETTINGS["TITLE"]
   ```

   Assign items and never a new dictionary. `SPECTACULAR_SETTINGS` also holds the bundled Swagger assets, the path prefix, the enum names and the hook that writes the limits into the description, and a new dictionary drops all of them.

2. Restart the portal and open `/api/v1/docs/`.

## Describe a type

1. Build the type's `ModelMetadata`. Everything it holds is optional:

   ```{literalinclude} ../example/cores/metadata.py
   :language: python
   :caption: cores/metadata.py
   ```

2. Set it as `metadata` on the type's registration, as the sediment sample's configuration does in the [portal developer's example](../../portal-developers/guides/registering-a-type.md).

3. Restart the portal and open the list of the type in the documentation.

## The result

The page shows your title and version, and your text at the top of the description. The description ends with FairDM's own sections on authentication, limits and paging. They are read from the settings each time the schema is generated, so they stay right when you change a limit or a page size. Don't write those numbers into your own text.

What a type's registration gives appears in these places:

| Registration | Appears in |
|---|---|
| `metadata.description`, else `description` on the configuration, else the model's docstring, else a sentence naming the type | The description of every operation of the type, and of the type's record |
| `metadata.authority` (`name`, `short_name`, `website`) | The description of the type's list operation, as the authority |
| `metadata.citation` (`text`, `doi`) | The same place, as the citation |
| `metadata.keywords` | The same place, as the keywords |
| `metadata.repository_url` | The external documentation link of the type's list operation |
| The model's `verbose_name_plural` | The title of each operation, such as `sediment samples: list` |
| The model's `verbose_name` | The title of the type's record |

`metadata.maintainer` and `metadata.maintainer_email` are never published, because the documentation is public and those are a person's details.

:::{admonition} Two settings that change nothing
:class: warning

`FAIRDM_API_TITLE` and `FAIRDM_API_DESCRIPTION` are the defaults `SPECTACULAR_SETTINGS` is built from when FairDM loads, before your settings run. Assigning them afterwards changes nothing, so assign the items of `SPECTACULAR_SETTINGS` as above. If you do replace the dictionary, keep `fairdm.api.schema.describe_api` in its `POSTPROCESSING_HOOKS` after `drf_spectacular.hooks.postprocess_schema_enums`, or the limits, the headings and the type descriptions are lost.
:::
