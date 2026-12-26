"""Examples for the recent activity reference page."""


def record_an_edit(dataset):
    from fairdm.contrib.activity.receivers import EDITED, record

    record(dataset, EDITED)


def gather_the_lines(dataset, user):
    from fairdm.contrib.activity.lines import ActivityLines

    lines = ActivityLines(dataset, user)
    newest = lines[:3]
    total = len(lines)
    return newest, total


def group_the_newest_lines(dataset, user):
    from fairdm.contrib.activity.lines import PANEL_LINES, ActivityLines, group_days

    lines = ActivityLines(dataset, user)[:PANEL_LINES]
    return group_days(lines)


def read_the_newest_line(dataset, user):
    from fairdm.contrib.activity.lines import ActivityLines

    line = ActivityLines(dataset, user)[:1][0]
    return line.kind, line.count, line.html


def fill_the_panel(dataset, request):
    from fairdm.contrib.activity.lines import recent_activity

    panel = recent_activity(dataset, request)
    return panel["days"], panel["more_url"]
    # more_url is "/datasets/<uuid>/activity/" when there are more lines


def find_the_full_list(dataset):
    from django.urls import reverse

    return reverse("dataset:activity", kwargs={"uuid": dataset.uuid})
    # "/datasets/<uuid>/activity/"


def a_longer_page():
    from fairdm.contrib.activity.plugins import ActivityList

    class LongerActivityList(ActivityList):
        paginate_by = 50

    return LongerActivityList
