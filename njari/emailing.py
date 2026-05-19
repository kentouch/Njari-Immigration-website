from django.conf import settings
from django.core.mail import EmailMultiAlternatives, get_connection
from django.templatetags.static import static
from django.template.loader import render_to_string


def brand_context(request=None):
    logo_url = static("branding/njari-logo.png")
    if request is not None:
        logo_url = request.build_absolute_uri(logo_url)
    return {
        "brand_name": "Njari Immigration",
        "logo_url": logo_url,
        "contact_email": getattr(settings, "REPLY_TO_EMAIL", "info@njari-immigration.ca"),
        "phone": "+1 514 210 3279 | +1 418 520 6776",
        "locations": [
            {
                "icon": "🇨🇦",
                "label": "Canada",
                "address": "T500 – 3055 Saint-Martin Ouest, Laval, Quebec, H7T 0J3, Canada",
            },
            {
                "icon": "🇧🇮",
                "label": "Bujumbura",
                "address": "20 Avenue Kunkiko, Bureau no. 11, Quartier Rohero II, Bujumbura, Burundi, en face de EMERAUDE Hôtel.",
            },
            {
                "icon": "🇧🇮",
                "label": "Ngozi",
                "address": "RN 6, Building SOCABU, Rez-de-Chaussée bureau numéro 9, Ngozi, Burundi",
            },
        ],
    }


def send_branded_email(subject, template_name, context, recipients, request=None, connection=None):
    email_context = {**brand_context(request), **context}
    text_body = render_to_string(f"njari/emails/{template_name}.txt", email_context)
    html_body = render_to_string(f"njari/emails/{template_name}.html", email_context)
    message = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=recipients,
        reply_to=[getattr(settings, "REPLY_TO_EMAIL", settings.DEFAULT_FROM_EMAIL)],
        connection=connection,
    )
    message.attach_alternative(html_body, "text/html")
    message.send(fail_silently=False)
    return True


def connection_from_attempt(attempt):
    return get_connection(
        backend=settings.EMAIL_BACKEND,
        host=attempt["host"],
        port=attempt["port"],
        username=attempt["username"],
        password=attempt["password"],
        use_tls=attempt["use_tls"],
        use_ssl=attempt["use_ssl"],
        timeout=attempt["timeout"],
    )
