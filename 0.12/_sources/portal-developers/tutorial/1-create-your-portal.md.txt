# 1. Create your portal

A FairDM portal starts from a template that writes the whole project, and Docker runs it with everything it needs.

This part generates the sediment cores portal from the portal template that FairDM ships, with [Copier](https://copier.readthedocs.io/), starts it with Docker Compose and prepares its database. It ends with the home page open in your browser, listing the two starter types that the template ships.

## Generate the portal

1. Run Copier from the folder where you keep your projects. It asks four questions.

   ```bash
   uvx copier copy --trust gh:FAIR-DM/fairdm sediment-portal
   ```

   | Question | Your answer |
   | --- | --- |
   | The portal's name, as its pages show it | `Sediment Cores` |
   | The Python package for its types | `sediments` |
   | The domain it is served at | `cores.example.org` |
   | The GitHub user or organisation it belongs to | your own, which is the one name to change |

   Copier takes the template from FairDM's newest release, and the portal pins FairDM at that release. `--trust` lets the template run `uv lock`, which writes `uv.lock`, a record of the version of each package.

2. Commit the portal, so that Git holds the files you change in the next parts.

   ```bash
   cd sediment-portal
   git init
   git add .
   git commit -m "Generate the portal from the FairDM portal template"
   ```

   The folder holds `config/` with the portal's settings, `sediments/` with its own types, and the Compose files that run it. The [developing and testing guide](../guides/developing-and-testing.md#what-the-template-holds) describes each file.

## Start the portal

1. Start the development stack. The first start downloads the images and installs the locked dependencies, which takes a few minutes.

   ```bash
   docker compose up --detach
   ```

   The output ends with a line for each container, such as `Container sediment-portal-beat-1 Started`, and the portal's own line says `Healthy` once it is ready.

2. Load the controlled vocabularies that FairDM's fields draw their terms from, and add the licences a dataset can carry.

   ```bash
   docker compose exec django python manage.py sync_vocabularies
   docker compose exec django python manage.py seed_licenses
   ```

   The first command prints, for each vocabulary, its address and the number of records it created. The second ends with `Created licence 'CC0 1.0'.` Both print warnings about vocabulary collections before their own output, and the warnings do not stop the portal.

3. Create one account for each role a portal has.

   ```bash
   docker compose exec django python manage.py create_dev_accounts
   ```

   The command prints `Created` and an address for each of five accounts. [Part 4](4-add-your-records.md) signs in as one of them.

4. Open <http://localhost:8000>, and reload the page after a minute if it does not open at first.

The home page is headed **Welcome to Sediment Cores**. Under **Samples and measurements** it lists **Rock Samples** under **Samples** and **Density Measurements** under **Measurements**, the template's starter types. [Part 2](2-describe-a-sample-type.md) replaces them with the sediment types.

```{image} images/1-home-starter-types.png
:alt: The Samples and measurements section of the home page, listing Rock Samples under Samples and Density Measurements under Measurements.
:width: 100%
```
