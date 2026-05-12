from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import (
    Service, Appointment, FAQ,
    ContactInquiry, Availability
)
from .models import Testimony, TeamMember


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['title', 'get_category_display', 'order', 'is_active', 'created_at']
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['title', 'title_fr', 'description', 'description_fr']
    ordering = ['order', 'title']
    
    fieldsets = (
        ('Service Information', {
            'fields': ('title', 'title_fr', 'category', 'description', 'description_fr', 'icon')
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active'),
            'description': 'Lower order numbers appear first. Uncheck to hide from public.'
        }),
    )


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['client_name', 'consultation_type', 'appointment_date', 'status_badge', 'payment_state', 'payment_provider', 'payment_reference', 'client_email', 'created_at']
    list_filter = ['status', 'paid', 'payment_provider', 'consultation_type', 'appointment_date', 'created_at']
    search_fields = ['client_name', 'client_email', 'client_phone', 'payment_reference', 'payment_transaction_id']
    ordering = ['-appointment_date']
    readonly_fields = ['created_at', 'updated_at', 'client_info']
    actions = ['mark_confirmed_paid']
    
    fieldsets = (
        ('Client Information', {
            'fields': ('client_name', 'client_email', 'client_phone', 'client_info')
        }),
        ('Appointment Details', {
            'fields': ('consultation_type', 'appointment_date', 'duration_minutes', 'notes')
        }),
        ('Status & Timestamps', {
            'fields': (
                'status',
                'paid',
                'payment_reference',
                'payment_provider',
                'payment_checkout_url',
                'payment_transaction_id',
                'payment_status',
                'admin_notification_sent_at',
                'client_notification_sent_at',
                'payment_followup_sent_at',
                'confirmation_email_sent_at',
                'admin_payment_confirmation_sent_at',
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        colors = {
            'pending': '#FFA500',
            'pending_payment': '#FFC107',
            'confirmed': '#28A745',
            'completed': '#17A197',
            'cancelled': '#DC3545',
        }
        color = colors.get(obj.status, '#6C757D')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def client_info(self, obj):
        return format_html(
            '<b>Name:</b> {}<br><b>Email:</b> {}<br><b>Phone:</b> {}',
            obj.client_name,
            obj.client_email,
            obj.client_phone
        )
    client_info.short_description = 'Client Details'

    @admin.display(description='Payment state')
    def payment_state(self, obj):
        if obj.paid:
            return 'Paid'
        if obj.status == 'pending_payment':
            return 'Pending payment'
        return obj.get_status_display()

    @admin.action(description='Mark selected appointments as confirmed and paid')
    def mark_confirmed_paid(self, request, queryset):
        queryset.update(status='confirmed', paid=True, payment_status='manual_confirmed')


@admin.register(Testimony)
class TestimonyAdmin(admin.ModelAdmin):
    list_display = ['author_name', 'rating', 'is_featured', 'created_at']
    list_filter = ['is_featured', 'created_at']
    search_fields = ['author_name', 'author_role', 'author_role_fr', 'message', 'message_fr']
    ordering = ['-is_featured', '-created_at']
    fieldsets = (
        ('Client Story', {
            'fields': ('author_name', 'author_role', 'author_role_fr', 'message', 'message_fr')
        }),
        ('Display Settings', {
            'fields': ('rating', 'is_featured', 'photo')
        }),
    )


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ['name', 'role', 'is_active', 'order']
    list_filter = ['is_active']
    search_fields = ['name', 'role', 'role_fr', 'bio', 'bio_fr']
    ordering = ['order', 'name']


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'category', 'order', 'is_active', 'created_at']
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['question', 'question_fr', 'answer', 'answer_fr']
    ordering = ['category', 'order']
    
    fieldsets = (
        ('FAQ Content', {
            'fields': ('question', 'question_fr', 'answer', 'answer_fr', 'category')
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active'),
            'description': 'Lower order numbers appear first'
        }),
    )


@admin.register(ContactInquiry)
class ContactInquiryAdmin(admin.ModelAdmin):
    list_display = ['name', 'inquiry_type', 'status_badge', 'created_at', 'view_action']
    list_filter = ['status', 'inquiry_type', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at', 'inquiry_preview']
    
    fieldsets = (
        ('Contact Information', {
            'fields': ('name', 'email', 'phone')
        }),
        ('Inquiry Details', {
            'fields': ('inquiry_type', 'subject', 'inquiry_preview')
        }),
        ('Response', {
            'fields': ('response', 'status'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        colors = {
            'new': '#FF6B6B',
            'read': '#4ECDC4',
            'responded': '#45B7D1',
            'archived': '#95A5A6',
        }
        color = colors.get(obj.status, '#6C757D')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def inquiry_preview(self, obj):
        return format_html('<p>{}</p>', obj.message[:200] + ('...' if len(obj.message) > 200 else ''))
    inquiry_preview.short_description = 'Message'
    
    def view_action(self, obj):
        url = reverse('admin:njari_contactinquiry_change', args=[obj.pk])
        return format_html('<a class="button" href="{}">View</a>', url)
    view_action.short_description = 'Action'


@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ['get_day_display', 'start_time', 'end_time', 'is_active']
    list_filter = ['day_of_week', 'is_active']
    list_editable = ['is_active']
    ordering = ['day_of_week', 'start_time']
    
    fieldsets = (
        ('Availability Slot', {
            'fields': ('day_of_week', 'start_time', 'end_time')
        }),
        ('Status', {
            'fields': ('is_active',),
        }),
    )
    
    def get_day_display(self, obj):
        return obj.get_day_of_week_display()
    get_day_display.short_description = 'Day'


# Customize admin site
admin.site.site_header = "Njari Immigration - Admin"
admin.site.site_title = "Njari Admin"
admin.site.index_title = "Welcome to Njari Immigration Management System"
