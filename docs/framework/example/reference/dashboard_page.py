"""The home view of the dashboard page reference."""


def home_view():
    from fairdm.views.generic import FairDMHomeView

    class PortalHomeView(FairDMHomeView):
        dashboard_template_name = "portal/dashboard.html"
        dashboard_work_limit = 10

    return PortalHomeView
