from django.urls import path
from . import views

app_name = 'njari'

urlpatterns = [
    # Frontend URLs
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    
    # Services
    path('services/', views.services, name='services'),
    path('services/<int:pk>/', views.service_detail, name='service_detail'),
    
    # Testimonies (replaces previous Immigration Pathways page)
    path('testimonies/', views.testimonies, name='testimonies'),
    
    # Appointments
    path('appointments/book/', views.appointment_booking, name='appointment_booking'),
    path('appointments/<int:pk>/payment/', views.appointment_payment, name='appointment_payment'),
    path('appointments/<int:pk>/confirmation/', views.appointment_confirmation, name='appointment_confirmation'),
    path('appointments/payment/flutterwave/', views.flutterwave_payment_callback, name='flutterwave_payment_callback'),
    
    # Contact
    path('contact/', views.contact_inquiry, name='contact_inquiry'),
    path('contact/<int:pk>/confirmation/', views.contact_confirmation, name='contact_confirmation'),
    
    # Team page (replaces FAQ)
    path('team/', views.team_page, name='team'),
    
]
