from django import template

register = template.Library()

@register.simple_tag(takes_context=True)
def format_price(context, amount, original_currency='USD'):
    try:
        val = float(amount or 0)
    except (ValueError, TypeError):
        val = 0.0

    curr = context.get('preferred_currency', 'USD')
    orig = (original_currency or 'USD').upper()

    # Convert to USD base first
    if orig == 'INR':
        usd_val = val / 80.0
    else:
        usd_val = val

    # Convert to preferred
    if curr == 'INR':
        final_val = usd_val * 80.0
        return f"₹{final_val:,.0f}"
    else:
        return f"${usd_val:,.2f}".rstrip('0').rstrip('.') if usd_val % 1 == 0 else f"${usd_val:,.2f}"


@register.filter
def in_list(value, item_list):
    if not item_list:
        return False
    try:
        return value in item_list or str(value) in [str(x) for x in item_list]
    except Exception:
        return False


@register.filter
def get_dict_item(dictionary, key):
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None
