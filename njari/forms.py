from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from datetime import timedelta
from .models import Appointment, ContactInquiry, Availability


class AppointmentBookingForm(forms.ModelForm):
    """Form for clients to book appointments"""
    
    class Meta:
        model = Appointment
        fields = ['client_name', 'client_email', 'client_phone', 'consultation_type', 'appointment_date', 'notes']
        widgets = {
            'client_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Full Name'),
                'required': True,
            }),
            'client_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': _('Email Address'),
                'required': True,
            }),
            'client_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+1 514 210 3279 | +1 418 520 6776',
                'required': True,
            }),
            'consultation_type': forms.Select(attrs={
                'class': 'form-control',
                'required': True,
            }),
            'appointment_date': forms.DateTimeInput(attrs={
                'class': 'form-control d-none',
                'type': 'datetime-local',
                'required': True,
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': _('Any additional notes or questions...'),
                'rows': 4,
            }),
        }

    def clean_appointment_date(self):
        appointment_date = self.cleaned_data.get('appointment_date')
        
        # Validate that appointment is at least 1 hour in the future
        if appointment_date and appointment_date <= timezone.now() + timedelta(hours=1):
            raise forms.ValidationError(
                _('Please select a date and time at least 1 hour in the future.')
            )
        
        if not appointment_date:
            return appointment_date

        appointment_time = appointment_date.timetz().replace(tzinfo=None)
        appointment_end = (appointment_date + timedelta(minutes=60)).timetz().replace(tzinfo=None)
        hour = appointment_date.hour
        if hour < 9 or hour >= 17:
            raise forms.ValidationError(
                _('Please select a time between 9 AM and 5 PM.')
            )
        
        # Validate against availability
        day_of_week = appointment_date.weekday()
        availabilities = Availability.objects.filter(
            day_of_week=day_of_week,
            is_active=True
        )
        
        if not availabilities.exists():
            raise forms.ValidationError(
                _('We are not available on this day. Please select another date.')
            )

        fits_available_window = any(
            appointment_time >= availability.start_time and appointment_end <= availability.end_time
            for availability in availabilities
        )
        if not fits_available_window:
            raise forms.ValidationError(
                _('Please select one of the available consultation slots.')
            )

        appointment_end_dt = appointment_date + timedelta(minutes=60)
        overlapping = Appointment.objects.filter(
            status__in=['pending', 'pending_payment', 'confirmed'],
            appointment_date__lt=appointment_end_dt,
            appointment_date__gte=appointment_date - timedelta(minutes=240),
        )
        for appointment in overlapping:
            if appointment.appointment_date < appointment_end_dt and appointment.end_time > appointment_date:
                raise forms.ValidationError(
                    _('This consultation slot has just been booked. Please choose another available time.')
                )
        
        return appointment_date


class ContactInquiryForm(forms.ModelForm):
    """Form for general inquiries"""
    
    class Meta:
        model = ContactInquiry
        fields = ['name', 'email', 'phone', 'inquiry_type', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Full Name'),
                'required': True,
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': _('Email Address'),
                'required': True,
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
            }),
            'inquiry_type': forms.Select(attrs={
                'class': 'form-control',
                'required': True,
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Subject'),
                'required': True,
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': _('Your message...'),
                'rows': 5,
                'required': True,
            }),
        }

