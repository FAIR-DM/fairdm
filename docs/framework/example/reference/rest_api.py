"""Short examples for the REST API reference page."""


def record_address():
    """The address of one sediment sample in the API."""
    from django.urls import reverse

    return reverse(
        "api:samples-sediment-samples-detail",
        kwargs={"uuid": "smgvQVKcvohr7ManTzLJL8J"},
    )
