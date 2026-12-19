from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
@shared_task
def send_activation_email(email,full_name):
    return send_mail("AirBooking account approved",f"Hello {full_name}, your account has been approved. You can now sign in.",settings.DEFAULT_FROM_EMAIL,[email])
