def may_hold_tokens(user):
    """Say whether a person may create and use API tokens."""
    return user.groups.filter(name="API users").exists()
