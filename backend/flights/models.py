from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
class Flight(models.Model):
    class Status(models.TextChoices): ON_TIME="ON_TIME","On time"; DELAYED="DELAYED","Delayed"; CANCELLED="CANCELLED","Cancelled"
    airline=models.CharField(max_length=120); flight_number=models.CharField(max_length=20,unique=True)
    departure_airport=models.CharField(max_length=10,db_index=True); arrival_airport=models.CharField(max_length=10,db_index=True)
    departure_at=models.DateTimeField(db_index=True); arrival_at=models.DateTimeField()
    ticket_price=models.DecimalField(max_digits=10,decimal_places=2,validators=[MinValueValidator(0)])
    total_seats=models.PositiveIntegerField(validators=[MinValueValidator(1)]); available_seats=models.PositiveIntegerField()
    status=models.CharField(max_length=12,choices=Status.choices,default=Status.ON_TIME)
    class Meta: ordering=["departure_at"]
    def clean(self):
        if self.arrival_at<=self.departure_at: raise ValidationError("Arrival must be after departure.")
        if self.available_seats>self.total_seats: raise ValidationError("Available seats cannot exceed total seats.")
    def __str__(self): return f"{self.flight_number} {self.departure_airport}-{self.arrival_airport}"
