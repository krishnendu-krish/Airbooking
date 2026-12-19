from django.contrib import admin
from .models import Booking
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display=("reference","user","flight","seats","total_price","payment_status","status","booked_at")
    list_filter=("status","payment_status")
