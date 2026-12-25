from django import template

from ..overview import loan_links

register = template.Library()


@register.simple_tag(takes_context=True)
def loans_for(context, sample):
    """Name the loan pages the person viewing the sample may open."""
    return loan_links(context["request"], sample)
