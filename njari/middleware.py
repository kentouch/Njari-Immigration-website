from django.conf import settings
from django.utils import translation


class PrimaryLanguageMiddleware:
    """Keep French as the default unless a visitor chooses another language."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        language_cookie = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)

        if not language_cookie:
            primary_language = settings.LANGUAGE_CODE.split("-")[0]
            translation.activate(primary_language)
            request.LANGUAGE_CODE = primary_language

        return self.get_response(request)
