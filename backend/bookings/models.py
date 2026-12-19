import uuid
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from flights.models import Flight
class Booking(models.Model):
    class PaymentStatus(models.TextChoices): PENDING="PENDING","Pending"; PAID="PAID","Paid"; FAILED="FAILED","Failed"
    class Status(models.TextChoices): CONFIRMED="CONFIRMED","Confirmed"; CANCELLED="CANCELLED","Cancelled"
    reference=models.CharField(max_length=16,unique=True,editable=False)
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="bookings")
    flight=models.ForeignKey(Flight,on_delete=models.PROTECT,related_name="bookings")
    seats=models.PositiveIntegerField(validators=[MinValueValidator(1)])
    total_price=models.DecimalField(max_digits=12,decimal_places=2)
    payment_status=models.CharField(max_length=10,choices=PaymentStatus.choices,default=PaymentStatus.PENDING)
    status=models.CharField(max_length=10,choices=Status.choices,default=Status.CONFIRMED)
    booked_at=models.DateTimeField(auto_now_add=True)
    def save(self,*args,**kwargs):
        if not self.reference: self.reference=uuid.uuid4().hex[:12].upper()
        super().save(*args,**kwargs)
