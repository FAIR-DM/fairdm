### Changed

- The Bootstrap Icons 1.13.1 stylesheet and font now ship with FairDM as static files under `fairdm/static/libs/bootstrap-icons/`, with their MIT licence, and every page links them from the portal's own address instead of `cdn.jsdelivr.net`. A portal that sets `icon_stylesheet` in its own `MVP_CONFIG` keeps the address it set.
