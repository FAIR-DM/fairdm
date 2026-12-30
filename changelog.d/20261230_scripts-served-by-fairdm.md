### Changed

- htmx 2.0.10, ECharts 6.1.0 and MapLibre GL JS 5.24.0 now ship with FairDM as static files and are served from the portal's own address, so a visitor's address is no longer sent to a public CDN and a portal works without internet access. Their licences (0BSD, Apache-2.0 and BSD-3-Clause) are in the same folders under `fairdm/static/libs/`. A portal that overrides `overview.chart_library` or `overview.map_library` keeps working unchanged.
- The buttons that open or close a dialog, and the copy button on a record card, no longer use inline `onclick` handlers, so a portal can send a Content-Security-Policy that allows no inline script.

### Documentation

- The container deployment guide and the container reference publish the portal's port on `127.0.0.1` only, and say why: the portal trusts the `X-Forwarded-Proto` header.
