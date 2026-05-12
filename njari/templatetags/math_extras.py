from django import template

register = template.Library()


@register.filter(name='mul')
def mul(value, arg):
    
    try:
        # Accept values like '3', '3.0', 3, 3.5
        v = float(value)
        a = float(arg)
        result = v * a
        # If both were integers (no fractional part), return int
        if v.is_integer() and a.is_integer():
            return int(result)
        return result
    except (TypeError, ValueError):
        return ''
