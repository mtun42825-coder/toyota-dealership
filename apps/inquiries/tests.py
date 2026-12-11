from django.contrib.auth.models import User
from django.test import TestCase
from apps.bookings.models import TestDriveBooking
from apps.vehicles.models import Vehicle
from .models import VehicleInquiry


class InquiryAndStaffTests(TestCase):
    def setUp(self):
        self.vehicle = Vehicle.objects.create(
            model_name="RAV4", variant="XLE", year=2024, price=120000000
        )

    def test_vehicle_information_request_is_saved(self):
        response = self.client.post(
            "/inquiries/vehicle/{}/".format(self.vehicle.slug),
            {
                "customer_name": "May Lin",
                "email": "may@example.com",
                "phone": "123",
                "subject": "Is this available?",
                "message": "Please confirm availability.",
            },
        )
        self.assertEqual(response.status_code, 302)
        inquiry = VehicleInquiry.objects.get()
        self.assertEqual(inquiry.vehicle, self.vehicle)
        self.assertEqual(inquiry.status, VehicleInquiry.Status.NEW)

    def test_general_contact_form_is_saved(self):
        response = self.client.post(
            "/contact/",
            {
                "customer_name": "May Lin",
                "email": "may@example.com",
                "phone": "123",
                "subject": "Hello",
                "message": "A general question.",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertIsNone(VehicleInquiry.objects.get().vehicle)

    def test_only_staff_can_view_dashboard_and_update_status(self):
        response = self.client.get("/staff/")
        self.assertEqual(response.status_code, 302)
        booking = TestDriveBooking.objects.create(
            vehicle=self.vehicle,
            customer_name="May Lin",
            email="may@example.com",
            phone="123",
            preferred_date="2030-01-01",
            preferred_time="10:00",
        )
        inquiry = VehicleInquiry.objects.create(
            vehicle=self.vehicle,
            customer_name="May Lin",
            email="may@example.com",
            subject="Question",
            message="Hello",
        )
        customer = User.objects.create_user(
            username="customer", password="Safe-password-489!"
        )
        self.client.force_login(customer)
        self.assertEqual(self.client.get("/staff/").status_code, 302)
        staff = User.objects.create_user(
            username="staff", password="Safe-password-489!", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get("/staff/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total vehicles")
        self.assertContains(response, "Pending bookings")
        self.client.post(
            "/staff/bookings/{}/status/".format(booking.pk), {"status": "approved"}
        )
        self.client.post(
            "/staff/inquiries/{}/status/".format(inquiry.pk), {"status": "in_progress"}
        )
        booking.refresh_from_db()
        inquiry.refresh_from_db()
        self.assertEqual(booking.status, "approved")
        self.assertEqual(inquiry.status, "in_progress")

    def test_staff_reports_and_csv_export_are_protected_and_safe(self):
        inquiry = VehicleInquiry.objects.create(
            vehicle=self.vehicle,
            customer_name="May Lin",
            email="may@example.com",
            subject="Spreadsheet",
            message="=1+1",
        )
        self.assertEqual(self.client.get("/staff/reports/").status_code, 302)
        customer = User.objects.create_user(
            username="shopper", password="Safe-password-489!"
        )
        self.client.force_login(customer)
        self.assertEqual(self.client.get("/staff/reports/").status_code, 302)
        staff = User.objects.create_user(
            username="staffreport", password="Safe-password-489!", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get("/staff/reports/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sales status summary")
        response = self.client.get("/staff/reports/?export=inquiries")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv; charset=utf-8")
        self.assertIn(b"'=1+1", response.content)
