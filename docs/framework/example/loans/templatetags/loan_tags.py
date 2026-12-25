from django import template

from loans.waiting import waiting_for

register = template.Library()


@register.simple_tag(takes_context=True)
def waiting_loans(context):
    """Return the loans waiting for the signed-in person to decide."""
    return waiting_for(context["request"].user)
