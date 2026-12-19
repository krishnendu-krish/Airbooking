from rest_framework import serializers
from .models import Flight
class FlightSerializer(serializers.ModelSerializer):
    class Meta: model=Flight; fields="__all__"; read_only_fields=["available_seats"]
    def validate(self,attrs):
        departure=attrs.get("departure_at",getattr(self.instance,"departure_at",None))
        arrival=attrs.get("arrival_at",getattr(self.instance,"arrival_at",None))
        if departure and arrival and arrival<=departure:
            raise serializers.ValidationError({"arrival_at":"Arrival must be after departure."})
        if self.instance and "total_seats" in attrs:
            occupied=self.instance.total_seats-self.instance.available_seats
            if attrs["total_seats"]<occupied:
                raise serializers.ValidationError({"total_seats":"Cannot reduce capacity below seats already booked."})
        return attrs
class FlightStatusSerializer(serializers.ModelSerializer):
    class Meta: model=Flight; fields=["status"]
