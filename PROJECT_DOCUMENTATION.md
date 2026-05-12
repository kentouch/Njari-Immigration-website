# Njari Immigration Project Documentation

## Overview

Njari Immigration is a Django 4.2 website for a Canadian immigration consultancy. It supports public service pages, bilingual content, contact inquiries, team/testimonial management, appointment booking, branded email notifications, and optional Flutterwave checkout.

The codebase is prepared for both development and production:

- Development keeps using local `.env` settings and SQLite by default.
- Production values must be provided through environment variables.
- Secrets, local databases, uploaded media, virtual environments, and generated Python files are excluded from Git by `.gitignore`.

## Main Features

- Public pages: home, about, services, service detail, testimonies, team, contact, appointment booking, payment review, and confirmation.
- Content management: services, FAQs, testimonies, team members, appointments, inquiries, and availability are managed through Django admin.
- Bilingual content: French is the default language, English is available through the language switcher, and database-backed content uses manual French fields.
- Appointment booking: users choose generated one-hour slots based on active availability and existing pending/confirmed appointments.
- Payment workflow: appointments start as `pending_payment`; Flutterwave can create secure checkout links when enabled and correctly configured.
- Email workflow: appointment and contact flows send branded HTML emails with text fallbacks to clients and admin recipients.

## Configuration

Copy `.env.example` to `.env` for local development and set production values in the host environment.

Required production values:

```env
SECRET_KEY=replace-with-a-long-random-production-secret
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CSRF_TRUSTED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

Email values:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=yourgmail@gmail.com
EMAIL_HOST_PASSWORD=your_gmail_app_password
DEFAULT_FROM_EMAIL=info@njari-immigration.ca
REPLY_TO_EMAIL=info@njari-immigration.ca
NOTIFICATION_EMAIL_RECIPIENTS=owner@example.com,admin@example.com
```

Payment values:

```env
CONSULTATION_FEE_AMOUNT=215.00
CONSULTATION_FEE_CURRENCY=CAD
PAYMENT_EMAIL=payments@example.com
FLUTTERWAVE_ENABLED=False
FLUTTERWAVE_PUBLIC_KEY=
FLUTTERWAVE_SECRET_KEY=
FLUTTERWAVE_API_BASE_URL=https://api.flutterwave.com/v3
```

When `DEBUG=False`, Django security settings enable HTTPS redirect, secure cookies, HSTS, and proxy SSL handling.

## Appointment Process

1. Staff creates active weekly availability in Django admin.
2. The booking page generates available slots for the next 21 days.
3. The backend validates that the selected slot is at least one hour in the future, fits an active availability window, and does not overlap pending or confirmed appointments.
4. A valid booking is saved as `pending_payment` with a unique reference such as `NJARI-20260510-00012`.
5. The client and admin receive booking emails.
6. The client reviews the payment page.
7. If Flutterwave is enabled and keys are valid, the app creates a new checkout session.
8. Flutterwave redirects back to the callback URL and the app verifies transaction ID, reference, currency, amount, and success status.
9. Verified payments mark the appointment `paid=True` and `status=confirmed`, then send confirmation emails.
10. Failed or unverified payments remain pending for staff review in Django admin.

## Email Process

Email sending is centralized in `njari/emailing.py`.

- HTML templates live in `templates/njari/emails/*.html`.
- Text fallbacks live in `templates/njari/emails/*.txt`.
- Branding data is provided by `brand_context()`.
- SMTP fallback attempts handle common STARTTLS/SSL mismatch issues.
- Appointment email timestamps prevent duplicate sends for the same appointment event.

Production email checklist:

- Use a real SMTP provider or verified Google Workspace/Gmail app password.
- Configure SPF, DKIM, and DMARC for `info@njari-immigration.ca`.
- Keep `DEFAULT_FROM_EMAIL` aligned with the verified sender.
- Set `REPLY_TO_EMAIL` to the address staff actively monitors.

## Translation Process

French is the primary language. Fixed interface text uses Django i18n in Python and templates:

- Python: `gettext()` or `gettext_lazy()`
- Templates: `{% trans %}` and `{% blocktrans %}`

Database content uses paired manual fields and model properties:

- `Service.title` / `Service.title_fr`
- `Service.description` / `Service.description_fr`
- `TeamMember.role` / `TeamMember.role_fr`
- `TeamMember.bio` / `TeamMember.bio_fr`
- `Testimony.message` / `Testimony.message_fr`
- `FAQ.question` / `FAQ.question_fr`
- `FAQ.answer` / `FAQ.answer_fr`

After editing fixed strings, run:

```powershell
python manage.py makemessages -l fr
python manage.py compilemessages -l fr
```

## Admin Process

Use Django admin at `/admin/` for operational management.

- Appointments: filter by status, paid state, provider, type, and date.
- Appointments can be bulk marked confirmed and paid when payment is verified manually.
- Inquiries: track new, read, responded, and archived states.
- Availability: maintain active consultation windows.
- Content: maintain services, team, testimonials, and FAQs.

The previous custom `/admin/appointments/` and `/admin/inquiries/` views were removed because they duplicated Django admin and referenced templates that were not present.

## Database Notes

SQLite remains the development default. For production, use the database service provided by your host, preferably PostgreSQL, and update `DATABASES` or add a database URL parser such as `dj-database-url` before deployment.

The old immigration pathway and required document models were already deleted by migration `0010`. The public frontend activity log has now been removed by migration `0011` because it could grow quickly and duplicated analytics/logging concerns better handled outside the app.

## GitHub Migration Steps

1. Review `.env` and confirm it is not committed.
2. Keep `.env.example` committed as the template for other environments.
3. Initialize Git from the project root:

```powershell
git init
git add .
git status
git commit -m "Prepare Njari Immigration project for GitHub"
```

4. Create an empty private GitHub repository.
5. Connect the remote:

```powershell
git remote add origin https://github.com/<your-user-or-org>/<repo-name>.git
git branch -M main
git push -u origin main
```

6. On GitHub, add repository secrets or deployment environment variables for production values.
7. Keep active feature work in development branches:

```powershell
git checkout -b dev
git push -u origin dev
git checkout -b feature/<feature-name>
```

8. Merge features into `dev` first, test them, then merge stable work into `main` for production.

Suggested branch policy:

- `main`: production-ready code only.
- `dev`: integration branch for the next release.
- `feature/*`: individual features and fixes.

## Deployment Checklist

- `DEBUG=False`
- Strong `SECRET_KEY`
- Real `ALLOWED_HOSTS`
- Real `CSRF_TRUSTED_ORIGINS`
- Production database configured and migrated
- `python manage.py collectstatic`
- SMTP credentials verified
- Flutterwave live keys configured only after test checkout succeeds
- Domain email authentication configured
- Admin password changed and staff accounts reviewed
- Backups enabled for database and media uploads

## Maintenance Commands

```powershell
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py compilemessages -l fr
python manage.py collectstatic
```

## Change Log

### 2026-05-10

- Removed hard-coded email and Flutterwave credentials from settings.
- Added environment-driven production settings.
- Added `.gitignore` and `requirements.txt`.
- Removed unused custom admin views and the frontend activity logging table.
- Fixed appointment validation when multiple availability windows exist for the same day.
- Improved branded email base layout.
- Updated documentation to reflect the actual translation, payment, email, admin, and GitHub migration processes.
