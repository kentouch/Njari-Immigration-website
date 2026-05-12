from datetime import datetime, time, timedelta

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .forms import AppointmentBookingForm
from .models import Appointment, Availability
from .views import _flutterwave_enabled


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
    @override_settings(FLUTTERWAVE_ENABLED=False, FLUTTERWAVE_PUBLIC_KEY="", FLUTTERWAVE_SECRET_KEY="")
    def test_flutterwave_disabled_without_keys(self):
        self.assertFalse(_flutterwave_enabled())

    @override_settings(SECURE_SSL_REDIRECT=False)
    def test_flutterwave_callback_without_reference_returns_to_booking(self):
        response = self.client.get("/appointments/payment/flutterwave/")

        self.assertRedirects(response, reverse("njari:appointment_booking"), fetch_redirect_response=False)
