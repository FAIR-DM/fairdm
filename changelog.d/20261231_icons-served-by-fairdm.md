### Changed

- Bootstrap Icons 1.13.1, the stylesheet and its font, now ships with FairDM as static files and is served from the portal's own address, so pages no longer load it from `cdn.jsdelivr.net`, a visitor's address is not sent to a public CDN, and icons show without internet access. The icons look the same. Its licence (MIT) is in `fairdm/static/libs/bootstrap-icons/`. FairDM sets this through `MVP_CONFIG["icon_stylesheet"]`; a portal that sets its own value keeps it.
