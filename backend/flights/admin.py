from django.contrib import admin
from .models import Flight
@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display=("flight_number","airline","departure_airport","arrival_airport","departure_at","available_seats","status")
    list_filter=("status","departure_airport","arrival_airport")
