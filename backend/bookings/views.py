from django.db import transaction
from django.db import OperationalError
from django.db.models import F,Sum
import time
from rest_framework import generics,serializers
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsApprovedUser,IsAdminUserRole
from .models import Booking
from .serializers import BookingCreateSerializer,BookingSerializer,BookingUpdateSerializer
from flights.models import Flight
class BookingListCreateView(generics.ListCreateAPIView):
    permission_classes=[IsAuthenticated,IsApprovedUser]
    def get_queryset(self): return Booking.objects.filter(user=self.request.user).select_related("flight").order_by("-booked_at")
    def get_serializer_class(self): return BookingCreateSerializer if self.request.method=="POST" else BookingSerializer
    def create(self,request,*args,**kwargs):
        # SQLite can report SQLITE_LOCKED immediately for a competing writer; retry
        # the whole request so the guarded seat update can observe the committed result.
        for attempt in range(5):
            try:
                return super().create(request,*args,**kwargs)
            except OperationalError as exc:
                if "locked" not in str(exc).lower() or attempt==4:
                    raise
                time.sleep(0.05*(attempt+1))
    @transaction.atomic
    def perform_create(self,serializer):
        flight_id=serializer.validated_data["flight_id"]; seats=serializer.validated_data["seats"]
        if seats<1: raise serializers.ValidationError({"seats":"Must reserve at least one seat."})
        updated=Flight.objects.filter(pk=flight_id,available_seats__gte=seats,status__in=["ON_TIME","DELAYED"]).update(available_seats=F("available_seats")-seats)
        if not updated: raise serializers.ValidationError({"flight_id":"Flight is cancelled or there are not enough seats."})
        flight=Flight.objects.get(pk=flight_id)
        serializer.save(user=self.request.user,flight=flight,total_price=flight.ticket_price*seats,payment_status="PAID",status="CONFIRMED")
class BookingDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class=BookingSerializer; permission_classes=[IsAuthenticated,IsApprovedUser]; http_method_names=["get","put","patch","delete","options"]
    def get_serializer_class(self): return BookingUpdateSerializer if self.request.method in ("PUT","PATCH") else BookingSerializer
    def get_queryset(self): return Booking.objects.filter(user=self.request.user).select_related("flight")
    @transaction.atomic
    def perform_update(self,serializer):
        booking=serializer.instance; new_seats=serializer.validated_data.get("seats",booking.seats); difference=new_seats-booking.seats
        if new_seats<1: raise serializers.ValidationError({"seats":"Must reserve at least one seat."})
        if difference>0:
            changed=Flight.objects.filter(pk=booking.flight_id,available_seats__gte=difference,status__in=["ON_TIME","DELAYED"]).update(available_seats=F("available_seats")-difference)
            if not changed: raise serializers.ValidationError({"seats":"Not enough seats are available to increase this booking."})
        elif difference<0:
            released=-difference
            changed=Flight.objects.filter(pk=booking.flight_id,available_seats__lte=F("total_seats")-released).update(available_seats=F("available_seats")+released)
            if not changed: raise serializers.ValidationError({"seats":"The flight inventory has changed; please refresh and try again."})
        flight=Flight.objects.get(pk=booking.flight_id)
        serializer.save(total_price=flight.ticket_price*new_seats)
    @transaction.atomic
    def perform_destroy(self,instance):
        changed=Flight.objects.filter(pk=instance.flight_id,available_seats__lte=F("total_seats")-instance.seats).update(available_seats=F("available_seats")+instance.seats)
        if not changed: raise serializers.ValidationError({"detail":"The flight inventory changed; refresh before deleting this booking."})
        instance.delete()
class BookingStatsView(generics.GenericAPIView):
    permission_classes=[IsAdminUserRole]
    def get(self,request):
        qs=Booking.objects.all()
        return Response({"booking_count":qs.count(),"confirmed_count":qs.filter(status="CONFIRMED").count(),"paid_total":qs.filter(payment_status="PAID").aggregate(total=Sum("total_price"))["total"] or 0})
