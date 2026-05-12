from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext as _
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json
import logging

from .models import (
    Service, Appointment, FAQ,
    ContactInquiry, Availability,
    Testimony, TeamMember
)
from .forms import AppointmentBookingForm, ContactInquiryForm
from .emailing import connection_from_attempt, send_branded_email

logger = logging.getLogger(__name__)


def _consultation_fee():
    return {
        "amount": getattr(settings, "CONSULTATION_FEE_AMOUNT", "215.00"),
        "currency": getattr(settings, "CONSULTATION_FEE_CURRENCY", "CAD"),
        "payment_email": getattr(settings, "PAYMENT_EMAIL", settings.DEFAULT_FROM_EMAIL),
        "payment_note": getattr(settings, "PAYMENT_NOTE", _("Payment instructions will be confirmed by email.")),
    }


def _generate_payment_reference(appointment):
    return f"NJARI-{appointment.created_at:%Y%m%d}-{appointment.pk:05d}"


def _flutterwave_enabled():
    return bool(getattr(settings, "FLUTTERWAVE_ENABLED", False) and _flutterwave_config_ready())


def _is_placeholder_flutterwave_key(value):
    value = (value or "").strip()
    placeholders = ("", "FLWPUBK_TEST-SANDBOXDEMOKEY-X", "FLWSECK_TEST-SANDBOXDEMOKEY-X")
    return value in placeholders or "xxxxxxxx" in value.lower()


def _flutterwave_config_ready():
    public_key = getattr(settings, "FLUTTERWAVE_PUBLIC_KEY", "")
    secret_key = getattr(settings, "FLUTTERWAVE_SECRET_KEY", "")
    return not (
        _is_placeholder_flutterwave_key(public_key)
        or _is_placeholder_flutterwave_key(secret_key)
    )


def _flutterwave_config_message():
    if not getattr(settings, "FLUTTERWAVE_ENABLED", False):
        return _("Online payment is currently disabled.")
    if not _flutterwave_config_ready():
        return _(
            "Flutterwave is enabled, but the configured keys are placeholders. "
            "Please add real Flutterwave test or live keys before starting checkout."
        )
    return ""


def _flutterwave_headers():
    return {
        "Authorization": f"Bearer {settings.FLUTTERWAVE_SECRET_KEY}",
        "Content-Type": "application/json",
    }


def _flutterwave_request(path, method="GET", payload=None):
    body = None
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")

    request = Request(
        f"{settings.FLUTTERWAVE_API_BASE_URL.rstrip('/')}/{path.lstrip('/')}",
        data=body,
        headers=_flutterwave_headers(),
        method=method,
    )

    try:
        with urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        logger.exception("Flutterwave API request failed: %s", exc)
        return None


def _create_flutterwave_payment(request, appointment):
    if not _flutterwave_config_ready():
        appointment.payment_provider = "flutterwave"
        appointment.payment_checkout_url = ""
        appointment.payment_status = "config_invalid"
        appointment.save(update_fields=["payment_provider", "payment_checkout_url", "payment_status"])
        return ""

    fee = _consultation_fee()
    tx_ref = appointment.payment_reference
    callback_url = request.build_absolute_uri(
        reverse("njari:flutterwave_payment_callback")
    )
    payload = {
        "tx_ref": tx_ref,
        "amount": str(fee["amount"]),
        "currency": fee["currency"],
        "redirect_url": callback_url,
        "customer": {
            "email": appointment.client_email,
            "phonenumber": appointment.client_phone,
            "name": appointment.client_name,
        },
        "customizations": {
            "title": "Njari Immigration",
            "description": _("Consultation payment"),
        },
        "meta": {
            "appointment_id": appointment.pk,
            "payment_reference": tx_ref,
        },
    }

    response = _flutterwave_request("payments", method="POST", payload=payload)
    payment_link = (response or {}).get("data", {}).get("link")
    if payment_link:
        appointment.payment_provider = "flutterwave"
        appointment.payment_checkout_url = payment_link
        appointment.payment_status = (response or {}).get("status", "")
        appointment.save(update_fields=["payment_provider", "payment_checkout_url", "payment_status"])
        return payment_link
    appointment.payment_provider = "flutterwave"
    appointment.payment_status = "checkout_failed"
    appointment.save(update_fields=["payment_provider", "payment_status"])
    return ""


def _amount_matches(received_amount, expected_amount):
    try:
        received = Decimal(str(received_amount)).quantize(Decimal("0.01"))
        expected = Decimal(str(expected_amount)).quantize(Decimal("0.01"))
        return received >= expected
    except (InvalidOperation, TypeError):
        return False


def _verify_flutterwave_transaction(transaction_id):
    if not transaction_id:
        return None
    return _flutterwave_request(f"transactions/{transaction_id}/verify")


def _available_consultation_slots(days=21, duration_minutes=60):
    now = timezone.localtime()
    earliest = now + timedelta(hours=1)
    availabilities = Availability.objects.filter(is_active=True).order_by("day_of_week", "start_time")
    availability_by_day = {}
    for availability in availabilities:
        availability_by_day.setdefault(availability.day_of_week, []).append(availability)

    latest = now + timedelta(days=days + 1)
    appointments = Appointment.objects.filter(
        status__in=["pending", "pending_payment", "confirmed"],
        appointment_date__gte=now - timedelta(hours=4),
        appointment_date__lte=latest,
    )

    slots_by_date = []
    for day_offset in range(days):
        current_date = (now + timedelta(days=day_offset)).date()
        day_availability = availability_by_day.get(current_date.weekday(), [])
        day_slots = []

        for availability in day_availability:
            slot_start = timezone.make_aware(datetime.combine(current_date, availability.start_time))
            window_end = timezone.make_aware(datetime.combine(current_date, availability.end_time))
            while slot_start + timedelta(minutes=duration_minutes) <= window_end:
                slot_end = slot_start + timedelta(minutes=duration_minutes)
                is_available = slot_start >= earliest and not any(
                    appointment.appointment_date < slot_end and appointment.end_time > slot_start
                    for appointment in appointments
                )
                if is_available:
                    day_slots.append(slot_start)
                slot_start += timedelta(minutes=duration_minutes)

        if day_slots:
            slots_by_date.append({"date": current_date, "slots": day_slots})

    return slots_by_date


def _notification_recipients():
    recipients = getattr(settings, "NOTIFICATION_EMAIL_RECIPIENTS", None) or []
    return recipients if recipients else [settings.DEFAULT_FROM_EMAIL]


def _appointment_payment_url(request, appointment):
    return request.build_absolute_uri(
        reverse("njari:appointment_payment", args=[appointment.pk])
    )


def _appointment_rows(appointment, fee):
    return [
        (_("Appointment"), timezone.localtime(appointment.appointment_date).strftime("%Y-%m-%d %H:%M")),
        (_("Payment Reference"), appointment.payment_reference),
        (_("Consultation Fee"), f"{fee['amount']} {fee['currency']}"),
    ]


def _build_smtp_fallback_attempts():
    attempts = [
        {
            "host": settings.EMAIL_HOST,
            "port": settings.EMAIL_PORT,
            "username": settings.EMAIL_HOST_USER,
            "password": settings.EMAIL_HOST_PASSWORD,
            "use_tls": settings.EMAIL_USE_TLS,
            "use_ssl": settings.EMAIL_USE_SSL,
            "timeout": getattr(settings, "EMAIL_TIMEOUT", None),
        }
    ]

    # Common provider fallback when STARTTLS/SSL settings are mismatched.
    if settings.EMAIL_BACKEND == "django.core.mail.backends.smtp.EmailBackend":
        if settings.EMAIL_USE_TLS and not settings.EMAIL_USE_SSL:
            attempts.append({**attempts[0], "use_tls": False, "use_ssl": True, "port": 465})
        elif settings.EMAIL_USE_SSL and not settings.EMAIL_USE_TLS:
            attempts.append({**attempts[0], "use_tls": True, "use_ssl": False, "port": 587})
        else:
            attempts.append({**attempts[0], "use_tls": True, "use_ssl": False, "port": 587})
            attempts.append({**attempts[0], "use_tls": False, "use_ssl": True, "port": 465})

    # Deduplicate identical configs.
    unique_attempts = []
    seen = set()
    for attempt in attempts:
        key = (attempt["host"], attempt["port"], attempt["use_tls"], attempt["use_ssl"], attempt["username"])
        if key not in seen:
            seen.add(key)
            unique_attempts.append(attempt)
    return unique_attempts


def _send_branded_email_with_smtp_fallback(subject, template_name, context, recipients, request=None):
    last_error = None
    for attempt in _build_smtp_fallback_attempts():
        try:
            connection = connection_from_attempt(attempt)
            send_branded_email(
                subject=subject,
                template_name=template_name,
                context=context,
                recipients=recipients,
                request=request,
                connection=connection,
            )
            return True
        except Exception as exc:
            last_error = exc

    if last_error is not None:
        logger.exception("Branded email delivery failed after SMTP fallback attempts: %s", last_error)
    return False


def _send_appointment_email_once(appointment, sent_field, subject, template_name, context, recipients, request=None):
    if getattr(appointment, sent_field):
        return True

    if _send_branded_email_with_smtp_fallback(subject, template_name, context, recipients, request=request):
        setattr(appointment, sent_field, timezone.now())
        appointment.save(update_fields=[sent_field, "updated_at"])
        return True
    return False


def _send_appointment_submission_notifications(request, appointment):
    fee = _consultation_fee()
    admin_rows = [
        (_("Name"), appointment.client_name),
        (_("Email"), appointment.client_email),
        (_("Phone"), appointment.client_phone),
        (_("Consultation Type"), appointment.get_consultation_type_display()),
        (_("Date & Time"), timezone.localtime(appointment.appointment_date).strftime("%Y-%m-%d %H:%M")),
        (_("Payment Reference"), appointment.payment_reference),
        (_("Amount Due"), f"{fee['amount']} {fee['currency']}"),
        (_("Status"), _("Pending payment")),
    ]
    admin_sent = _send_appointment_email_once(
        appointment,
        "admin_notification_sent_at",
        _("New appointment request from %(name)s") % {"name": appointment.client_name},
        "appointment_admin",
        {"title": _("New appointment request"), "rows": admin_rows},
        _notification_recipients(),
        request=request,
    )

    client_sent = _send_appointment_email_once(
        appointment,
        "client_notification_sent_at",
        _("Appointment received - payment required"),
        "appointment_client",
        {
            "title": _("Appointment received"),
            "appointment": appointment,
            "rows": _appointment_rows(appointment, fee),
            "payment_link": _appointment_payment_url(request, appointment),
        },
        [appointment.client_email],
        request=request,
    )
    return admin_sent and client_sent


def _send_payment_followup_email(request, appointment):
    return _send_appointment_email_once(
        appointment,
        "payment_followup_sent_at",
        _("Secure payment link for your Njari consultation"),
        "appointment_payment_followup",
        {
            "title": _("Secure payment link"),
            "appointment": appointment,
            "rows": _appointment_rows(appointment, _consultation_fee()),
            "payment_link": appointment.payment_checkout_url or _appointment_payment_url(request, appointment),
        },
        [appointment.client_email],
        request=request,
    )


def _send_payment_confirmation_notifications(request, appointment):
    fee = _consultation_fee()
    rows = _appointment_rows(appointment, fee)
    client_sent = _send_appointment_email_once(
        appointment,
        "confirmation_email_sent_at",
        _("Your Njari consultation is confirmed"),
        "appointment_payment_confirmed",
        {
            "title": _("Appointment confirmed"),
            "appointment": appointment,
            "rows": rows,
            "payment": fee,
        },
        [appointment.client_email],
        request=request,
    )
    admin_sent = _send_appointment_email_once(
        appointment,
        "admin_payment_confirmation_sent_at",
        _("Payment received for %(name)s") % {"name": appointment.client_name},
        "appointment_payment_confirmed_admin",
        {
            "title": _("Payment received"),
            "appointment": appointment,
            "rows": rows,
            "payment": fee,
        },
        _notification_recipients(),
        request=request,
    )
    return client_sent and admin_sent


def home(request):
    """Homepage view with overview of services"""
    services = Service.objects.filter(is_active=True).order_by('order')
    testimonies = Testimony.objects.filter().order_by('-is_featured', '-created_at')[:4]
    faqs = FAQ.objects.filter(is_active=True, category='services').order_by('order')[:3]
    
    context = {
        'services': services,
        'testimonies': testimonies,
        'faqs': faqs,
    }
    return render(request, 'njari/home.html', context)


def services(request):
    """Page showcasing all services"""
    services = Service.objects.filter(is_active=True).order_by('order')
    
    context = {
        'services': services,
    }
    return render(request, 'njari/services.html', context)


def service_detail(request, pk):
    """Detailed view of a single service"""
    service = get_object_or_404(Service, pk=pk, is_active=True)
    all_services = Service.objects.filter(is_active=True).order_by('order')
    
    context = {
        'service': service,
        'all_services': all_services,
    }
    return render(request, 'njari/service_detail.html', context)


def testimonies(request):
    """Public testimonies page (replaces previous pathways page)"""
    testimonies_qs = Testimony.objects.filter().order_by('-is_featured', '-created_at')
    context = {
        'testimonies': testimonies_qs,
    }
    return render(request, 'njari/testimonies.html', context)


def appointment_booking(request):
    """Page for booking appointments with dynamic availability"""
    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            # mark as pending payment until payment is completed
            appointment.status = 'pending_payment'
            appointment.paid = False
            appointment.save()
            appointment.payment_reference = _generate_payment_reference(appointment)
            appointment.save(update_fields=["payment_reference"])

            email_sent = _send_appointment_submission_notifications(request, appointment)

            if not email_sent:
                messages.warning(
                    request,
                    _("Appointment saved, but email delivery failed. Please verify SMTP settings."),
                )

            return redirect('njari:appointment_payment', pk=appointment.pk)
    else:
        form = AppointmentBookingForm()
    
    availabilities = Availability.objects.filter(is_active=True).order_by('day_of_week', 'start_time')
    
    context = {
        'form': form,
        'availabilities': availabilities,
        'slots_by_date': _available_consultation_slots(),
        'payment': _consultation_fee(),
    }
    return render(request, 'njari/appointment_booking.html', context)


def appointment_payment(request, pk):
    """Checkout step after booking and before final confirmation."""
    appointment = get_object_or_404(Appointment, pk=pk)

    if appointment.paid:
        return redirect("njari:appointment_confirmation", pk=appointment.pk)

    if request.method == "POST":
        if _flutterwave_enabled():
            # Always create a fresh checkout session so stale links from old or
            # invalid Flutterwave keys are not reused.
            payment_link = _create_flutterwave_payment(request, appointment)
            if payment_link:
                _send_payment_followup_email(request, appointment)
                return redirect(payment_link)
            messages.warning(
                request,
                _("We could not start secure payment. Please try again or contact us with your payment reference."),
            )
        else:
            message = _flutterwave_config_message() or _(
                "Online payment is not enabled yet. Please use the payment reference shown below when contacting our team."
            )
            messages.info(
                request,
                message,
            )

    context = {
        "appointment": appointment,
        "payment": _consultation_fee(),
        "flutterwave_enabled": _flutterwave_enabled(),
        "flutterwave_config_message": _flutterwave_config_message(),
    }
    return render(request, "njari/appointment_payment.html", context)


def appointment_confirmation(request, pk):
    """Confirmation page after booking"""
    appointment = get_object_or_404(Appointment, pk=pk)
    
    context = {
        'appointment': appointment,
        'payment': _consultation_fee(),
    }
    return render(request, 'njari/appointment_confirmation.html', context)


def flutterwave_payment_callback(request):
    """Handle Flutterwave redirect after a consultation payment attempt."""
    transaction_id = request.GET.get("transaction_id") or request.GET.get("id")
    tx_ref = request.GET.get("tx_ref", "")
    callback_status = request.GET.get("status", "")

    if not tx_ref:
        messages.warning(
            request,
            _("Payment callback was missing a payment reference. Please contact us if you completed payment."),
        )
        return redirect("njari:appointment_booking")

    appointment = get_object_or_404(Appointment, payment_reference=tx_ref)
    appointment.payment_provider = "flutterwave"
    appointment.payment_transaction_id = transaction_id or appointment.payment_transaction_id
    appointment.payment_status = callback_status or appointment.payment_status

    verification = _verify_flutterwave_transaction(transaction_id)
    data = (verification or {}).get("data", {})
    fee = _consultation_fee()

    verified = (
        (verification or {}).get("status") == "success"
        and data.get("status") == "successful"
        and data.get("tx_ref") == appointment.payment_reference
        and data.get("currency") == fee["currency"]
        and _amount_matches(data.get("amount"), fee["amount"])
    )

    if verified:
        appointment.paid = True
        appointment.status = "confirmed"
        appointment.payment_status = "successful"
        appointment.save(
            update_fields=[
                "paid",
                "status",
                "payment_provider",
                "payment_transaction_id",
                "payment_status",
                "updated_at",
            ]
        )
        _send_payment_confirmation_notifications(request, appointment)
    else:
        appointment.payment_status = data.get("status") or callback_status or "unverified"
        messages.warning(
            request,
            _("We could not verify the payment automatically. Please contact us with your payment reference."),
        )

    if not verified:
        appointment.save(
            update_fields=[
                "paid",
                "status",
                "payment_provider",
                "payment_transaction_id",
                "payment_status",
                "updated_at",
            ]
        )
    return redirect("njari:appointment_confirmation", pk=appointment.pk)


def contact_inquiry(request):
    """Contact form page"""
    if request.method == 'POST':
        form = ContactInquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save()
            # send notification to admin and confirmation to user
            subject = _("New contact inquiry: %(subject)s") % {"subject": inquiry.subject}
            rows = [
                (_("Name"), inquiry.name),
                (_("Email"), inquiry.email),
                (_("Phone"), inquiry.phone or _("Not provided")),
                (_("Inquiry Type"), inquiry.get_inquiry_type_display()),
                (_("Subject"), inquiry.subject),
            ]
            admin_sent = _send_branded_email_with_smtp_fallback(
                subject,
                "contact_admin",
                {"title": _("New contact inquiry"), "inquiry": inquiry, "rows": rows},
                _notification_recipients(),
                request=request,
            )

            user_subject = _("We received your inquiry")
            user_sent = _send_branded_email_with_smtp_fallback(
                user_subject,
                "contact_client",
                {"title": _("Inquiry received"), "inquiry": inquiry},
                [inquiry.email],
                request=request,
            )

            if not (admin_sent and user_sent):
                messages.warning(
                    request,
                    _("Inquiry saved, but email delivery failed. Please verify SMTP settings."),
                )
            return redirect('njari:contact_confirmation', pk=inquiry.pk)
    else:
        form = ContactInquiryForm()
    
    context = {
        'form': form,
    }
    return render(request, 'njari/contact_inquiry.html', context)


def contact_confirmation(request, pk):
    """Confirmation page after contact submission"""
    inquiry = get_object_or_404(ContactInquiry, pk=pk)
    
    context = {
        'inquiry': inquiry,
    }
    return render(request, 'njari/contact_confirmation.html', context)


def team_page(request):
    """Team page (replaces FAQ) showing team members and roles"""
    members = TeamMember.objects.filter(is_active=True).order_by('order')
    context = {
        'members': members,
    }
    return render(request, 'njari/team.html', context)


def about(request):
    """About us page"""
    return render(request, 'njari/about.html')

