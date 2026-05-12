from django import template

from njari.translation import localized_value


register = template.Library()


@register.simple_tag
def localized(default_text, fr=""):
    return localized_value(default_text, fr=fr)
