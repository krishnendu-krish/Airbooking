from rest_framework import serializers
from .models import Booking
class BookingCreateSerializer(serializers.ModelSerializer):
    flight_id=serializers.IntegerField(min_value=1,write_only=True)
    class Meta: model=Booking; fields=["id","flight_id","seats","reference","total_price","payment_status","status","booked_at"]; read_only_fields=["id","reference","total_price","payment_status","status","booked_at"]
class BookingSerializer(serializers.ModelSerializer):
    flight_id=serializers.IntegerField(source="flight.id",read_only=True)
    class Meta: model=Booking; fields=["id","reference","flight_id","seats","total_price","payment_status","status","booked_at"]
class BookingUpdateSerializer(serializers.ModelSerializer):
    flight_id=serializers.IntegerField(source="flight.id",read_only=True)
    class Meta:
        model=Booking; fields=["id","reference","flight_id","seats","total_price","payment_status","status","booked_at"]
        read_only_fields=["id","reference","flight_id","total_price","payment_status","status","booked_at"]
