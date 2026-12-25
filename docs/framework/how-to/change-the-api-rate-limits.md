# Change the API rate limits

The API limits how often one caller may ask, so that a crawler or a runaway script can't overload a small server. A portal changes those rates when its users or its server need something else.

You change the rate of a limit or remove it. It builds on [The REST API](../guides/the-rest-api.md#tokens-and-limits), which names the four throttles and the scope each reads. The [portal developer's API guide](../../portal-developers/guides/the-api.md#how-callers-are-limited) explains who is counted by what, and the [settings reference](../../portal-developers/reference/settings.md#default_throttle_rates) gives the rates a portal starts with.

## Change a rate

1. Open the settings module that calls `fairdm.setup()`.

2. After the call, assign the entries you want in `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`:

   ```{literalinclude} ../example/portal/rate_limits.py
   :language: python
   :caption: settings.py, after fairdm.setup()
   :start-at: REST_FRAMEWORK
   ```

   A rate is a number, a slash and a period: `second`, `minute`, `hour` or `day`. The API reads four scopes, `anon_burst`, `anon_day`, `user_burst` and `user_day`. The site search, for visitors who are not signed in, reads `search_anon_burst` for the results page, `search_panel_anon_burst` for the search dialog and `search_anon_day` for both. Assign entries and never a new dictionary, because [changing a setting](../../portal-developers/guides/settings.md#changing-a-setting) with a new dictionary replaces the whole value and drops the four API scopes. A site-search scope left out keeps its starting rate.

3. Restart the portal.

## Remove a limit

1. Set the rate of its scope to `None`:

   ```{literalinclude} ../example/portal/no_daily_limit.py
   :language: python
   :caption: settings.py, after fairdm.setup()
   :start-at: REST_FRAMEWORK
   ```

2. Restart the portal.

## The result

A caller over a limit is answered `429 Too Many Requests` with a `Retry-After` header that says how many seconds to wait. With `anon_burst` at `60/minute`, a visitor's sixty-first request in a minute is the first one refused.

The description at `/api/v1/docs/` is written from the same dictionary each time the schema is generated, so it lists the new rates. A scope set to `None` has no line, and a portal that removes every limit says so there.

:::{admonition} Limits count callers by address
:class: warning

A visitor is counted by network address, so the limits protect a portal behind a proxy only when the portal knows how many proxies stand in front of it. [Count API callers behind a proxy](../../portal-developers/how-to/count-api-callers-behind-a-proxy.md) sets that number.
:::

To change how many records a page holds, set `PAGE_SIZE`. A caller who asks for more with `?page_size=` gets at most `FAIRDM_API_MAX_PAGE_SIZE`, one of the [portal's settings](../../portal-developers/reference/settings.md#fairdm_api_max_page_size).
