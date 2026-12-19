from datetime import timedelta
from django.utils import timezone
from rest_framework.test import APITestCase
from django.test import TransactionTestCase
from django.db import connections
from concurrent.futures import ThreadPoolExecutor
from users.models import User
from flights.models import Flight
from .models import Booking

class BookingAPITests(APITestCase):
    def setUp(self):
        self.user=User.objects.create_user("book@example.com","Book","LongPassword123!",approval_status="APPROVED")
        self.flight=Flight.objects.create(airline="Air Test",flight_number="AT202",departure_airport="DEL",arrival_airport="BLR",departure_at=timezone.now()+timedelta(days=3),arrival_at=timezone.now()+timedelta(days=3,hours=3),ticket_price="125.00",total_seats=2,available_seats=2)
        self.client.force_authenticate(self.user)
    def test_booking_reserves_seats_and_rejects_overbooking(self):
        zero=self.client.post("/api/bookings/",{"flight_id":self.flight.pk,"seats":0},format="json")
        self.assertEqual(zero.status_code,400)
        first=self.client.post("/api/bookings/",{"flight_id":self.flight.pk,"seats":2},format="json")
        self.assertEqual(first.status_code,201); self.assertEqual(first.data["payment_status"],"PAID")
        self.assertEqual(first.data["total_price"],"250.00"); self.assertTrue(first.data["reference"])
        self.flight.refresh_from_db(); self.assertEqual(self.flight.available_seats,0)
        rejected=self.client.post("/api/bookings/",{"flight_id":self.flight.pk,"seats":1},format="json")
        self.assertEqual(rejected.status_code,400)
        self.assertEqual(self.client.get("/api/bookings/").data["count"],1)
        self.assertEqual(self.client.get(f"/api/bookings/{first.data['id']}/").status_code,200)
        other=User.objects.create_user("other@example.com","Other","LongPassword123!",approval_status="APPROVED")
        self.client.force_authenticate(other)
        self.assertEqual(self.client.get(f"/api/bookings/{first.data['id']}/").status_code,404)
    def test_admin_flight_management_restricted(self):
        response=self.client.get("/api/admin/flights/"); self.assertEqual(response.status_code,403)
    def test_admin_booking_statistics_endpoint(self):
        admin=User.objects.create_superuser("stats@example.com","Stats Admin","StrongPass123!")
        self.client.force_authenticate(admin)
        response=self.client.get("/api/admin/bookings/stats/")
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data["booking_count"],0)
    def test_booking_update_and_delete_keep_flight_inventory_consistent(self):
        created=self.client.post("/api/bookings/",{"flight_id":self.flight.pk,"seats":1},format="json")
        booking_id=created.data["id"]
        updated=self.client.patch(f"/api/bookings/{booking_id}/",{"seats":2},format="json")
        self.assertEqual(updated.status_code,200)
        self.assertEqual(updated.data["total_price"],"250.00")
        self.flight.refresh_from_db(); self.assertEqual(self.flight.available_seats,0)
        deleted=self.client.delete(f"/api/bookings/{booking_id}/")
        self.assertEqual(deleted.status_code,204)
        self.flight.refresh_from_db(); self.assertEqual(self.flight.available_seats,2)

class ConcurrentBookingTests(TransactionTestCase):
    reset_sequences=True
    def setUp(self):
        self.user=User.objects.create_user("race@example.com","Race","LongPassword123!",approval_status="APPROVED")
        self.flight=Flight.objects.create(airline="Air Test",flight_number="AT303",departure_airport="DEL",arrival_airport="GOI",departure_at=timezone.now()+timedelta(days=4),arrival_at=timezone.now()+timedelta(days=4,hours=2),ticket_price="90.00",total_seats=1,available_seats=1)
    def submit_booking(self):
        connections.close_all()
        try:
            user=User.objects.get(pk=self.user.pk)
            from rest_framework.test import APIClient
            client=APIClient(); client.force_authenticate(user)
            response=client.post("/api/bookings/",{"flight_id":self.flight.pk,"seats":1},format="json")
            return response.status_code
        finally:
            connections.close_all()
    def test_simultaneous_attempts_cannot_overbook(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes=list(pool.map(lambda _: self.submit_booking(),range(2)))
        self.flight.refresh_from_db()
        self.assertEqual(outcomes.count(201),1)
        self.assertEqual(outcomes.count(400),1)
        self.assertEqual(self.flight.available_seats,0)
        self.assertEqual(Booking.objects.filter(flight=self.flight).count(),1)
