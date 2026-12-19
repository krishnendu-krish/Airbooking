from datetime import timedelta
from django.utils import timezone
from rest_framework.test import APITestCase
from unittest.mock import patch
from users.models import User
from .models import Flight

class FlightAPITests(APITestCase):
    def setUp(self):
        self.user=User.objects.create_user("fly@example.com","Fly","LongPassword123!",approval_status="APPROVED")
        self.flight=Flight.objects.create(airline="Air Test",flight_number="AT101",departure_airport="DEL",arrival_airport="BOM",departure_at=timezone.now()+timedelta(days=2),arrival_at=timezone.now()+timedelta(days=2,hours=2),ticket_price=100,total_seats=3,available_seats=3)
    def test_search_requires_auth_and_filters(self):
        self.assertEqual(self.client.get("/api/flights/search/").status_code,401)
        pending=User.objects.create_user("pendingfly@example.com","Pending Fly","LongPassword123!")
        self.client.force_authenticate(pending)
        self.assertEqual(self.client.get("/api/flights/search/").status_code,403)
        self.client.force_authenticate(self.user)
        date=self.flight.departure_at.date().isoformat()
        response=self.client.get(f"/api/flights/search/?departure_airport=del&arrival_airport=BOM&date={date}&available=true")
        self.assertEqual(response.status_code,200); self.assertEqual(len(response.data["results"]),1)
        self.assertEqual(self.client.get(f"/api/flights/{self.flight.pk}/").status_code,200)
        with patch("flights.services.os.getenv",return_value=None):
            status_info=self.client.get(f"/api/flights/{self.flight.pk}/status/")
        self.assertEqual(status_info.status_code,200)
        self.assertEqual(status_info.data["source"],"stored"); self.assertFalse(status_info.data["live"])
    def test_admin_can_update_status_and_user_cannot(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.put(f"/api/admin/flights/{self.flight.pk}/status/",{"status":"DELAYED"},format="json").status_code,403)
        admin=User.objects.create_superuser("root@example.com","Root","StrongPass123!")
        self.client.force_authenticate(admin)
        response=self.client.put(f"/api/admin/flights/{self.flight.pk}/status/",{"status":"DELAYED"},format="json")
        self.assertEqual(response.status_code,200)
        self.flight.refresh_from_db(); self.assertEqual(self.flight.status,"DELAYED")
        created=self.client.post("/api/admin/flights/",{"airline":"New Air","flight_number":"NA303","departure_airport":"DEL","arrival_airport":"MAA","departure_at":(timezone.now()+timedelta(days=5)).isoformat(),"arrival_at":(timezone.now()+timedelta(days=5,hours=3)).isoformat(),"ticket_price":"140.00","total_seats":5,"status":"ON_TIME"},format="json")
        self.assertEqual(created.status_code,201); self.assertEqual(created.data["available_seats"],5)
    def test_admin_can_delete_unbooked_flight_but_booked_flight_is_protected(self):
        from bookings.models import Booking
        admin=User.objects.create_superuser("flight-admin@example.com","Flight Admin","StrongPass123!")
        self.client.force_authenticate(admin)
        deletable=Flight.objects.create(airline="Delete Air",flight_number="DA001",departure_airport="DEL",arrival_airport="GOI",departure_at=timezone.now()+timedelta(days=7),arrival_at=timezone.now()+timedelta(days=7,hours=2),ticket_price=100,total_seats=2,available_seats=2)
        self.assertEqual(self.client.delete(f"/api/admin/flights/{deletable.pk}/").status_code,204)
        Booking.objects.create(user=self.user,flight=self.flight,seats=1,total_price=100,payment_status="PAID",status="CONFIRMED")
        blocked=self.client.delete(f"/api/admin/flights/{self.flight.pk}/")
        self.assertEqual(blocked.status_code,400)
