from django import template

register = template.Library()

@register.filter
def currency(value):
    return f"₹{value}"

@register.filter
def discount(value,percentage):
    return int(value)-(int(value)*(int(percentage)/100))

@register.filter
def discounted_price(price, percentage=10):
    """Apply discount to price"""
    try:
        discount_amount = float(price) * float(percentage) / 100
        return float(price) - discount_amount
    except (ValueError, TypeError):
        return price
