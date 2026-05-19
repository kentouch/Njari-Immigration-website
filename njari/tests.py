from datetime import datetime, time, timedelta

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .forms import AppointmentBookingForm
from .models import Appointment, Availability


class AppointmentBookingFormTests(TestCase):
    def _next_weekday(self, weekday):
        current = timezone.localdate()
        days_ahead = (weekday - current.weekday()) % 7
        if days_ahead == 0:
            days_ahead = 7
        return current + timedelta(days=days_ahead)

    def _aware_datetime(self, date_value, hour):
        return timezone.make_aware(datetime.combine(date_value, time(hour, 0)))

    def test_accepts_slot_in_any_active_availability_window(self):
        target_date = self._next_weekday(0)
        Availability.objects.create(day_of_week=0, start_time=time(9, 0), end_time=time(10, 0))
        Availability.objects.create(day_of_week=0, start_time=time(14, 0), end_time=time(16, 0))

        form = AppointmentBookingForm(
            data={
                "client_name": "Test Client",
                "client_email": "client@example.com",
                "client_phone": "+15145550123",
                "consultation_type": "general",
                "appointment_date": self._aware_datetime(target_date, 14).strftime("%Y-%m-%d %H:%M:%S"),
                "notes": "",
            }
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_rejects_overlapping_pending_payment_slot(self):
        target_date = self._next_weekday(1)
        slot = self._aware_datetime(target_date, 9)
        Availability.objects.create(day_of_week=1, start_time=time(9, 0), end_time=time(12, 0))
        Appointment.objects.create(
            client_name="Existing Client",
            client_email="existing@example.com",
            client_phone="+15145550124",
            consultation_type="general",
            appointment_date=slot,
            status="pending_payment",
        )

        form = AppointmentBookingForm(
            data={
                "client_name": "New Client",
                "client_email": "new@example.com",
                "client_phone": "+15145550125",
                "consultation_type": "general",
                "appointment_date": slot.strftime("%Y-%m-%d %H:%M:%S"),
                "notes": "",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("appointment_date", form.errors)


class PaymentFlowTests(TestCase):
    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        SECURE_SSL_REDIRECT=False,
    )
    def test_manual_payment_page_emails_invoice_instructions(self):
        slot = timezone.now() + timedelta(days=2)
        appointment = Appointment.objects.create(
            client_name="Manual Client",
            client_email="manual@example.com",
            client_phone="+15145550126",
            consultation_type="general",
            appointment_date=slot,
            status="pending_payment",
            payment_reference="NJARI-TEST-00001",
            payment_provider="manual",
            payment_status="invoice_sent",
        )

        response = self.client.post(reverse("njari:appointment_payment", args=[appointment.pk]))

        self.assertRedirects(response, reverse("njari:appointment_confirmation", args=[appointment.pk]))
        appointment.refresh_from_db()
        self.assertEqual(appointment.payment_provider, "manual")
        self.assertEqual(appointment.payment_status, "invoice_sent")
        self.assertTrue(appointment.payment_followup_sent_at)
