from django.utils.translation import get_language


def active_language():
    return (get_language() or "en")[:2]


def localized_value(default_text, **translations):
    """Return a translated database value for the active Django language.

    Example:
        localized_value(obj.title, fr=obj.title_fr)

    Fixed interface text should use Django gettext in templates and Python.
    This helper is only for editable database content.
    """

    language = active_language()
    translated_text = translations.get(language)
    if translated_text:
        return translated_text
    return default_text or ""
