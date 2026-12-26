# The example portal

`sediments` is the app the portal developer guides build, and `config/` the settings package of the
portal that installs it, as the portal template lays it out. The guides show the template's own
Dockerfile and Compose stacks from `template/`. `vocabularies/` holds the copy of the vocabulary the app's texture field uses.
The guides include these files, so each example on those pages is code that runs.
`tests/test_docs/test_portal_developer_example.py` loads them with the test settings and checks that they
still work with the current FairDM.

The portal has a second app, `cores`, in `docs/framework/example/cores/`. It holds the code the
framework guides write against FairDM and imports `SedimentSample` from `sediments`.

Change the code here, not on the page, and the page follows.
