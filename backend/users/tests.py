from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from unittest.mock import patch
from django.test import override_settings
from django.core import mail
from .models import User
from .tasks import send_activation_email

class AuthenticationWorkflowTests(APITestCase):
    def setUp(self):
        self.admin=User.objects.create_superuser("admin@example.com","Admin","StrongPass123!")
    @patch("users.views.send_activation_email.delay")
    def test_registration_pending_and_login_blocked_then_approved(self, enqueue_email):
        response=self.client.post("/api/auth/register/",{"full_name":"Test User","email":"user@example.com","password":"LongPassword123!"},format="json")
        self.assertEqual(response.status_code,status.HTTP_201_CREATED)
        user=User.objects.get(email="user@example.com"); self.assertEqual(user.approval_status,"PENDING")
        denied=self.client.post("/api/auth/login/",{"email":"user@example.com","password":"LongPassword123!"},format="json")
        self.assertEqual(denied.status_code,status.HTTP_400_BAD_REQUEST)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get("/api/admin/users/pending/").status_code,200)
        approved_response=self.client.post(f"/api/admin/users/{user.pk}/approve/")
        self.assertEqual(approved_response.status_code,200)
        self.assertTrue(approved_response.data["activation_email_queued"])
        enqueue_email.assert_called_once_with(user.email,user.full_name)
        self.client.force_authenticate(user=None)
        approved=self.client.post("/api/auth/login/",{"email":"user@example.com","password":"LongPassword123!"},format="json")
        self.assertEqual(approved.status_code,200); self.assertIn("refresh",approved.data)
        refreshed=self.client.post("/api/auth/token/refresh/",{"refresh":approved.data["refresh"]},format="json")
        self.assertEqual(refreshed.status_code,200)
        user.refresh_from_db(); user.approval_status="REJECTED"; user.save(update_fields=["approval_status"])
        revoked_refresh=self.client.post("/api/auth/token/refresh/",{"refresh":approved.data["refresh"]},format="json")
        self.assertEqual(revoked_refresh.status_code,401)
    def test_rejected_login_and_admin_permissions(self):
        user=User.objects.create_user("reject@example.com","Reject","LongPassword123!",approval_status="REJECTED")
        response=self.client.post("/api/auth/login/",{"email":user.email,"password":"LongPassword123!"},format="json")
        self.assertEqual(response.status_code,400)
        self.client.force_authenticate(user)
        self.assertEqual(self.client.get("/api/admin/users/pending/").status_code,403)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.post(f"/api/admin/users/{user.pk}/reject/").status_code,200)
    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_activation_email_task_sends_email(self):
        mail.outbox.clear()
        result=send_activation_email.apply(args=["traveller@example.com","Traveller"])
        self.assertTrue(result.successful())
        self.assertEqual(len(mail.outbox),1)
        self.assertEqual(mail.outbox[0].to,["traveller@example.com"])
    @patch("users.views.send_activation_email.delay",side_effect=ConnectionError("redis is unavailable"))
    def test_approval_reports_email_queue_failure_without_reverting_account(self, enqueue_email):
        user=User.objects.create_user("queue@example.com","Queue User","LongPassword123!")
        self.client.force_authenticate(self.admin)
        response=self.client.post(f"/api/admin/users/{user.pk}/approve/")
        self.assertEqual(response.status_code,200)
        self.assertFalse(response.data["activation_email_queued"])
        user.refresh_from_db(); self.assertEqual(user.approval_status,"APPROVED")
    def test_vite_dev_origin_is_allowed_by_cors(self):
        response=self.client.options("/api/auth/login/",HTTP_ORIGIN="http://127.0.0.1:5173",HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST")
        self.assertEqual(response.get("Access-Control-Allow-Origin"),"http://127.0.0.1:5173")
    def test_admin_user_directory_filters_and_updates_active_state(self):
        user=User.objects.create_user("directory@example.com","Directory","LongPassword123!",approval_status="APPROVED")
        self.client.force_authenticate(self.admin)
        response=self.client.get("/api/admin/users/?approval_status=APPROVED")
        self.assertEqual(response.status_code,200)
        self.assertIn(user.email,[entry["email"] for entry in response.data["results"]])
        updated=self.client.patch(f"/api/admin/users/{user.pk}/",{"is_active":False},format="json")
        self.assertEqual(updated.status_code,200); self.assertFalse(updated.data["is_active"])
        user.refresh_from_db()
        self.client.force_authenticate(user)
        self.assertEqual(self.client.get("/api/auth/profile/").status_code,403)
        self.client.force_authenticate(self.admin)
        self_deactivation=self.client.patch(f"/api/admin/users/{self.admin.pk}/",{"is_active":False},format="json")
        self.assertEqual(self_deactivation.status_code,400)
        self.client.force_authenticate(user)
        self.assertEqual(self.client.get("/api/admin/users/").status_code,403)
    def test_admin_can_delete_user_without_bookings_and_protected_users_return_400(self):
        from flights.models import Flight
        from bookings.models import Booking
        from django.utils import timezone
        from datetime import timedelta
        user=User.objects.create_user("delete@example.com","Delete User","LongPassword123!",approval_status="APPROVED")
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.delete(f"/api/admin/users/{user.pk}/").status_code,204)
        protected=User.objects.create_user("protected@example.com","Protected User","LongPassword123!",approval_status="APPROVED")
        flight=Flight.objects.create(airline="Protect Air",flight_number="PA001",departure_airport="DEL",arrival_airport="BLR",departure_at=timezone.now()+timedelta(days=2),arrival_at=timezone.now()+timedelta(days=2,hours=2),ticket_price=100,total_seats=2,available_seats=1)
        Booking.objects.create(user=protected,flight=flight,seats=1,total_price=100,payment_status="PAID",status="CONFIRMED")
        self.assertEqual(self.client.delete(f"/api/admin/users/{protected.pk}/").status_code,400)
