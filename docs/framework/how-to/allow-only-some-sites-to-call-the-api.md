# Allow only some sites to call the API

A browser lets a page on any website call the portal's API until the portal names the sites it trusts. Naming them keeps the API for your own front end.

You list those sites in the settings module. It builds on [The REST API](../guides/the-rest-api.md#tokens-and-limits), which explains why the portal's sign-in cookie is never accepted from another origin. The settings used here are in the [settings reference](../../portal-developers/reference/settings.md#cors_allow_all_origins).

## Name the sites

1. Write the address of each site with its scheme and, when it isn't the default, its port. Leave out any path and any trailing slash.

2. After `fairdm.setup()` in the settings module, turn off the default and list the sites:

   ```{literalinclude} ../example/portal/allowed_sites.py
   :language: python
   :caption: settings.py, after fairdm.setup()
   ```

3. Leave `CORS_URLS_REGEX` as FairDM sets it. It limits cross-site answers to the addresses under `/api/`, and no other address answers another origin.

4. Restart the portal.

## The result

A browser lets a page on `https://cores.example.org` read the API's answers, and blocks a page on any other site. The answer to a listed site carries `Access-Control-Allow-Origin` with that site's address, and a page of the portal itself, such as `/`, answers no origin at all.

- **Credentials stay off** whichever list you use, so a browser never sends the portal's sign-in cookie from another site. A page on a listed site still sends a token to write or to read private records.
- **A preflight request** that asks to send the `Authorization` header is allowed.
- **A script, `curl` or a server** sends no origin and is not affected. To control who may write, [restrict API tokens to some people](restrict-api-tokens-to-some-people.md).

A page on another site sends an API token and never a cookie, because [tokens are created on the account pages](../../adr/0028-api-tokens-are-created-on-the-account-pages.md).
