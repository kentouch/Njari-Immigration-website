from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from njari.emailing import send_branded_email


class Command(BaseCommand):
    help = "Send a branded test email using the configured email backend."

    def add_arguments(self, parser):
        parser.add_argument(
            "recipient",
            nargs="?",
            default=None,
            help="Email address that should receive the test email.",
        )

    def handle(self, *args, **options):
        recipient = options["recipient"] or settings.DEFAULT_FROM_EMAIL
        backend = settings.EMAIL_BACKEND

        if backend == "django.core.mail.backends.smtp.EmailBackend":
            missing = [
                name
                for name in ("EMAIL_HOST", "EMAIL_HOST_USER", "EMAIL_HOST_PASSWORD")
                if not getattr(settings, name, "")
            ]
            if missing:
                raise CommandError(
                    "SMTP email is not ready. Missing: " + ", ".join(missing)
                )

        send_branded_email(
            subject="Njari Immigration email test",
            template_name="email_test",
            context={
                "title": "Email configuration test",
                "recipient": recipient,
                "backend": backend,
            },
            recipients=[recipient],
        )

        self.stdout.write(
            self.style.SUCCESS(f"Test email sent to {recipient} using {backend}.")
        )
