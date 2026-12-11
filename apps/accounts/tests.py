from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from apps.vehicles.models import Vehicle


class AccountWorkflowTests(TestCase):
    def test_registration_creates_secure_account_and_profile(self):
        response = self.client.post(
            "/account/register/",
            {
                "first_name": "Rina",
                "last_name": "Win",
                "username": "rina",
                "email": "rina@example.com",
                "password1": "Safe-password-489!",
                "password2": "Safe-password-489!",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="rina")
        self.assertNotEqual(user.password, "Safe-password-489!")
        self.assertTrue(hasattr(user, "customer_profile"))

    def test_profile_requires_login_and_renders(self):
        response = self.client.get("/account/profile/")
        self.assertEqual(response.status_code, 302)
        user = User.objects.create_user(username="rina", password="Safe-password-489!")
        self.client.force_login(user)
        response = self.client.get("/account/profile/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test-drive requests")

    def test_customer_booking_submission_and_past_date_rejection(self):
        vehicle = Vehicle.objects.create(
            model_name="Corolla", variant="Sport", year=2024, price=70000000
        )
        user = User.objects.create_user(
            username="driver", email="driver@example.com", password="Safe-password-489!"
        )
        self.client.force_login(user)
        booking_url = "/bookings/request/{}/".format(vehicle.slug)
        response = self.client.get(booking_url)
        self.assertEqual(response.status_code, 200)
        future = timezone.localdate() + timedelta(days=3)
        payload = {
            "customer_name": "Rina Win",
            "email": "rina@example.com",
            "phone": "+959123456789",
            "preferred_date": future.isoformat(),
            "preferred_time": "14:30",
            "message": "Afternoon if possible",
        }
        response = self.client.post(booking_url, payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(vehicle.test_drive_bookings.count(), 1)
        payload["preferred_date"] = (
            timezone.localdate() - timedelta(days=1)
        ).isoformat()
        response = self.client.post(booking_url, payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(vehicle.test_drive_bookings.count(), 1)
        self.assertContains(response, "Choose today or a future date")
