from django import template

register = template.Library()

@register.filter
def get_item(obj, key):
    """
    Custom template filter to get item from dictionary or model object by key.
    Usage: {{ my_dict|get_item:key }} or {{ model_obj|get_item:field_name }}
    """
    if isinstance(obj, dict):
        return obj.get(key)
    elif hasattr(obj, key):
        return getattr(obj, key)
    return None
