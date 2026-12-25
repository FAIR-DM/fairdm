from fairdm.plugins import holds_level


def on_the_team(request, sample):
    """Pass anyone who holds a level on the sample, or on the dataset or project above it."""
    return holds_level(request, "view", sample)


def can_edit(request, sample):
    """Pass anyone who may edit the sample."""
    return holds_level(request, "edit", sample)


def signed_in(request, sample):
    """Pass anyone with an account."""
    return request.user.is_authenticated
