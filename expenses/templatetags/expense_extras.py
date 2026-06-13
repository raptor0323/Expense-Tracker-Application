from django import template
from decimal import Decimal

register = template.Library()

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)

@register.filter
def subtract(value, arg):
    """Subtracts the arg from the value"""
    try:
        return Decimal(str(value or 0)) - Decimal(str(arg or 0))
    except (ValueError, TypeError):
        return 0
