"""Examples for the Sitemap reference page."""


def read_the_index(client):
    response = client.get("/sitemap.xml")
    return response.status_code, response.headers["X-Robots-Tag"]
    # (200, "noindex, noodp, noarchive")


def read_a_section(client):
    projects = client.get("/sitemap-projects.xml")
    people = client.get("/sitemap-people.xml")
    return projects.status_code, people.status_code
    # (200, 404)


def sections():
    from fairdm.sitemaps import SITEMAPS

    return list(SITEMAPS)
    # ["projects", "datasets", "samples", "measurements"]


def public_projects():
    from fairdm.sitemaps import PublicProjects

    sitemap = PublicProjects()
    return sitemap.items(), sitemap.get_latest_lastmod()
    # (the projects a visitor may open, the newest of their modified times)


def index_entry():
    from fairdm.sitemaps import IndexEntry

    return IndexEntry("https://portal.example.org/sitemap-projects.xml?p=2")
    # last_mod is None until a time is given


def mark(response):
    from fairdm.sitemaps import keep_out_of_search_results

    return keep_out_of_search_results(response)
    # response.headers["X-Robots-Tag"] == "noindex, noodp, noarchive"
