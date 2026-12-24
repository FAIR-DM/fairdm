### Security

- The site search refuses a visitor who is not signed in once they pass its limits, and runs no search. The results page at `search/` allows 30 searches a minute and answers `429 Too Many Requests` with a `Retry-After` header. The search dialog's results allow 120 requests a minute, as the dialog asks again while a person types, and say in the dialog when to try again. Both share a limit of 1000 a day. The rates are the `search_anon_burst`, `search_panel_anon_burst` and `search_anon_day` entries of `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`. A signed-in person is not limited.
- An API caller who is not signed in may ask for at most 100 records a page. `FAIRDM_API_ANON_MAX_PAGE_SIZE` sets the cap, and `FAIRDM_API_MAX_PAGE_SIZE` still applies to everyone when it is lower.
