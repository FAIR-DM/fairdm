# Restrict API tokens to some people

Every signed-in person may create API tokens unless the portal says otherwise. A portal whose scripts should run only for staff, or for a group it manages, names a function that decides who may.

You write that function and name it in the settings. It builds on [The REST API](../guides/the-rest-api.md#tokens-and-limits), which describes how a token is made and sent. The setting is `MVP_ACCOUNTS_API_TOKEN_ACCESS`, described in the [settings reference](../../portal-developers/reference/settings.md#mvp_accounts_api_token_access).

## Name the function

1. Write a function that takes the person and returns whether they may hold tokens. The sediment cores portal gives them to the people in a group called **API users**:

   ```{literalinclude} ../example/portal/access.py
   :language: python
   :caption: portal/access.py
   ```

2. Name the function in the settings module by its dotted path:

   ```{literalinclude} ../example/portal/token_access.py
   :language: python
   :caption: settings.py
   :start-at: MVP_ACCOUNTS_API_TOKEN_ACCESS
   ```

3. Restart the portal.

## The result

A person the function refuses sees no link to the token pages, and is answered `403` at the token list and at the create page. They still read public records through the API without a token. A visitor who isn't signed in never reaches the function and has no access to the token pages either way.

- **A token already held keeps working.** The function decides who reaches the pages and is not asked when a token is used, so delete the tokens of someone you remove from the group.
- **A path that can't be imported** raises `ImportError` when a page that calls the function is opened, so check the path.
- **To lift the restriction**, delete the setting.
- **The function guards the account pages and not the API**, because [tokens are created on the account pages](../../adr/0028-api-tokens-are-created-on-the-account-pages.md).
