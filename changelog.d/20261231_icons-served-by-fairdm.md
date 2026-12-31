### Changed

- The Bootstrap Icons stylesheet and its fonts (version 1.13.1, MIT licence) now ship with FairDM under `fairdm/static/libs/bootstrap-icons/` and are served from the portal's own address, so a page no longer loads anything from `cdn.jsdelivr.net`. A portal can send a Content-Security-Policy that allows styles and fonts only from its own address. `MVP_CONFIG["icon_stylesheet"]` points at the shipped file; a portal that sets it keeps its own value.
- The import menu, export menu, import steps and record list buttons draw their icons with the `c-icon` component. The icons look the same.
