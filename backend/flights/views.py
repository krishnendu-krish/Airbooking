from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from .models import Flight
from .serializers import FlightSerializer,FlightStatusSerializer
from users.permissions import IsAdminUserRole,IsApprovedUser
from .services import get_live_flight_status
from rest_framework.response import Response
from rest_framework.views import APIView
class FlightSearchView(generics.ListAPIView):
    serializer_class=FlightSerializer; permission_classes=[IsAuthenticated,IsApprovedUser]
    def get_queryset(self):
        qs=Flight.objects.all()
        for param,field in [("departure_airport","departure_airport__iexact"),("arrival_airport","arrival_airport__iexact")]:
            val=self.request.query_params.get(param)
            if val: qs=qs.filter(**{field:val})
        date=self.request.query_params.get("date")
        if date: qs=qs.filter(departure_at__date=date)
        available=self.request.query_params.get("available")
        if available and available.lower() in ("true","1","yes"): qs=qs.filter(available_seats__gt=0,status__in=["ON_TIME","DELAYED"])
        elif available and available.lower() in ("false","0","no"): qs=qs.filter(Q(available_seats=0)|Q(status="CANCELLED"))
        return qs
class FlightDetailView(generics.RetrieveAPIView):
    queryset=Flight.objects.all(); serializer_class=FlightSerializer; permission_classes=[IsAuthenticated,IsApprovedUser]
class FlightStatusInfoView(APIView):
    permission_classes=[IsAuthenticated,IsApprovedUser]
    def get(self,request,pk):
        flight=generics.get_object_or_404(Flight,pk=pk)
        return Response({"flight_id":flight.pk,"flight_number":flight.flight_number,**get_live_flight_status(flight)})
class AdminFlightListView(generics.ListCreateAPIView):
    queryset=Flight.objects.all(); serializer_class=FlightSerializer; permission_classes=[IsAdminUserRole]
    def perform_create(self,serializer):
        total=serializer.validated_data.get("total_seats",0)
        serializer.save(available_seats=total)
class AdminFlightDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset=Flight.objects.all(); serializer_class=FlightSerializer; permission_classes=[IsAdminUserRole]; http_method_names=["get","put","patch","delete","options"]
    def perform_update(self,serializer):
        flight=serializer.instance
        occupied=flight.total_seats-flight.available_seats
        new_total=serializer.validated_data.get("total_seats",flight.total_seats)
        serializer.save(available_seats=new_total-occupied)
    def perform_destroy(self,instance):
        try: instance.delete()
        except ProtectedError:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({"detail":"This flight has bookings and cannot be deleted."})
class AdminFlightStatusView(generics.UpdateAPIView):
    queryset=Flight.objects.all(); serializer_class=FlightStatusSerializer; permission_classes=[IsAdminUserRole]; http_method_names=["put","options"]
