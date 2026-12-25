from fairdm.contrib.contributors.views.team import TeamView


class PortalTeamView(TeamView):
    """The same people and roles as the Team page, each person drawn with the portal's card."""

    list_item_template = "portal/team_member.html"
    grid_config = {"cols": 1, "md": 2, "lg": 3, "gap": 6}
