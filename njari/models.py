from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from datetime import timedelta


class Service(models.Model):
    """Model for immigration services offered"""
    SERVICE_CATEGORIES = [
        ('verification', _('Profile Verification')),
        ('proofreading', _('Document Proofreading')),
        ('planning', _('Application Planning')),
        ('settlement', _('Settlement Assistance')),
    ]
    
    title = models.CharField(max_length=200)
    title_fr = models.CharField(max_length=200, blank=True, help_text=_("Optional French title"))
    category = models.CharField(max_length=50, choices=SERVICE_CATEGORIES)
    description = models.TextField()
    description_fr = models.TextField(blank=True, help_text=_("Optional French description"))
    icon = models.CharField(
        max_length=50,
        default='check-circle',
        help_text=_('Bootstrap icon name (e.g., check-circle, file-text, map, home)')
    )
    order = models.IntegerField(default=0, help_text=_('Display order'))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'title']
        verbose_name_plural = _("Services")

    def __str__(self):
        return self.localized_title

    @property
    def localized_title(self):
        from .translation import localized_value

        return localized_value(self.title, fr=self.title_fr)

    @property
    def localized_description(self):
        from .translation import localized_value

        return localized_value(self.description, fr=self.description_fr)


class Appointment(models.Model):
    """Model for client appointments"""
    STATUS_CHOICES = [
        ('pending', _('Pending Confirmation')),
        ('pending_payment', _('Pending Payment')),
        ('confirmed', _('Confirmed')),
        ('completed', _('Completed')),
        ('cancelled', _('Cancelled')),
    ]
    
    CONSULTATION_TYPES = [
        ('general', _('General Consultation')),
        ('profile_review', _('Profile Review')),
        ('document_check', _('Document Check')),
        ('settlement', _('Settlement Planning')),
    ]
    
    client_name = models.CharField(max_length=200)
    client_email = models.EmailField()
    client_phone = models.CharField(max_length=20)
    consultation_type = models.CharField(max_length=50, choices=CONSULTATION_TYPES)
    appointment_date = models.DateTimeField()
    duration_minutes = models.IntegerField(
        default=60,
        validators=[MinValueValidator(30), MaxValueValidator(240)]
    )
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending')
    paid = models.BooleanField(default=False)
    payment_reference = models.CharField(max_length=200, blank=True)
    payment_provider = models.CharField(max_length=50, blank=True)
    payment_checkout_url = models.URLField(blank=True)
    payment_transaction_id = models.CharField(max_length=100, blank=True)
    payment_status = models.CharField(max_length=50, blank=True)
    admin_notification_sent_at = models.DateTimeField(null=True, blank=True)
    client_notification_sent_at = models.DateTimeField(null=True, blank=True)
    payment_followup_sent_at = models.DateTimeField(null=True, blank=True)
    confirmation_email_sent_at = models.DateTimeField(null=True, blank=True)
    admin_payment_confirmation_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-appointment_date']

    def __str__(self):
        return f"{self.client_name} - {self.appointment_date.strftime('%Y-%m-%d %H:%M')}"

    @property
    def is_upcoming(self):
        return self.appointment_date > timezone.now()

    @property
    def end_time(self):
        return self.appointment_date + timedelta(minutes=self.duration_minutes)


class Testimony(models.Model):
    """Client testimonials shown on the site"""
    author_name = models.CharField(max_length=200)
    author_role = models.CharField(max_length=200, blank=True)
    author_role_fr = models.CharField(max_length=200, blank=True, help_text=_("Optional French author role"))
    message = models.TextField()
    message_fr = models.TextField(blank=True, help_text=_("Optional French testimonial"))
    rating = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(5)])
    is_featured = models.BooleanField(default=False)
    photo = models.ImageField(upload_to='testimonials/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_featured', '-created_at']

    def __str__(self):
        return f"{self.author_name} ({self.rating})"

    @property
    def localized_author_role(self):
        from .translation import localized_value

        return localized_value(self.author_role, fr=self.author_role_fr)

    @property
    def localized_message(self):
        from .translation import localized_value

        return localized_value(self.message, fr=self.message_fr)


class TeamMember(models.Model):
    """Team members displayed on the team page"""
    name = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    role_fr = models.CharField(max_length=200, blank=True, help_text=_("Optional French role"))
    bio = models.TextField(blank=True)
    bio_fr = models.TextField(blank=True, help_text=_("Optional French bio"))
    photo = models.ImageField(upload_to='team/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.name} - {self.localized_role}"

    @property
    def localized_role(self):
        from .translation import localized_value

        return localized_value(self.role, fr=self.role_fr)

    @property
    def localized_bio(self):
        from .translation import localized_value

        return localized_value(self.bio, fr=self.bio_fr)


class FAQ(models.Model):
    """Model for Frequently Asked Questions"""
    question = models.CharField(max_length=500)
    question_fr = models.CharField(max_length=500, blank=True, help_text=_("Optional French question"))
    answer = models.TextField()
    answer_fr = models.TextField(blank=True, help_text=_("Optional French answer"))
    category = models.CharField(
        max_length=50,
        choices=[
            ('services', _('Services')),
            ('process', _('Process')),
            ('documents', _('Documents')),
            ('fees', _('Fees & Payment')),
            ('timeline', _('Timeline')),
        ],
        default='general'
    )
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'order']
        verbose_name_plural = _("FAQs")

    def __str__(self):
        return self.localized_question

    @property
    def localized_question(self):
        from .translation import localized_value

        return localized_value(self.question, fr=self.question_fr)

    @property
    def localized_answer(self):
        from .translation import localized_value

        return localized_value(self.answer, fr=self.answer_fr)


class ContactInquiry(models.Model):
    """Model for general contact form inquiries"""
    INQUIRY_TYPES = [
        ('general', _('General Inquiry')),
        ('service_question', _('Service Question')),
        ('appointment', _('Appointment Request')),
        ('feedback', _('Feedback')),
    ]
    
    STATUS_CHOICES = [
        ('new', _('New')),
        ('read', _('Read')),
        ('responded', _('Responded')),
        ('archived', _('Archived')),
    ]
    
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    inquiry_type = models.CharField(max_length=50, choices=INQUIRY_TYPES)
    subject = models.CharField(max_length=300)
    message = models.TextField()
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='new')
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = _("Contact Inquiries")

    def __str__(self):
        return f"{self.name} - {self.subject}"


class Availability(models.Model):
    """Model for consultant availability for appointments"""
    DAYS_OF_WEEK = [
        (0, _('Monday')),
        (1, _('Tuesday')),
        (2, _('Wednesday')),
        (3, _('Thursday')),
        (4, _('Friday')),
        (5, _('Saturday')),
        (6, _('Sunday')),
    ]
    
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['day_of_week', 'start_time']
        verbose_name_plural = _("Availabilities")

    def __str__(self):
        return f"{self.get_day_of_week_display()} {self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')}"
