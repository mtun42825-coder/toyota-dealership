from decimal import Decimal
from io import BytesIO
import os
import tempfile
from PIL import Image
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from .models import Favorite, Vehicle, VehicleFeature, VehicleImage


class VehicleWorkflowTests(TestCase):
    def setUp(self):
        self.one = Vehicle.objects.create(
            model_name="RAV4",
            variant="Hybrid",
            year=2023,
            price=Decimal("100000000"),
            condition="used",
            body_type="suv",
            fuel_type="hybrid",
            transmission="cvt",
            mileage_km=18000,
            color="Silver",
            availability="available",
        )
        self.two = Vehicle.objects.create(
            model_name="Hilux",
            variant="GR Sport",
            year=2024,
            price=Decimal("150000000"),
            condition="new",
            body_type="pickup",
            fuel_type="diesel",
            transmission="automatic",
            mileage_km=0,
            availability="available",
        )
        self.user = User.objects.create_user(
            username="customer",
            email="customer@example.com",
            password="long-test-password-123",
        )

    def test_inventory_filters_against_database(self):
        response = self.client.get(
            "/cars/", {"model": "RAV4", "fuel_type": "hybrid", "price_max": "110000000"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "RAV4")
        self.assertNotContains(response, "Hilux GR Sport")

    def test_vehicle_details_and_recently_viewed_render(self):
        feature = VehicleFeature.objects.create(name="Reverse camera")
        self.one.features.add(feature)
        response = self.client.get("/cars/{}/".format(self.one.slug))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Specifications")
        self.assertContains(response, "Reverse camera")
        self.assertIn(self.one.pk, self.client.session["recently_viewed"])
        response = self.client.get("/")
        self.assertContains(response, "Recently viewed")

    def test_customer_can_save_and_remove_a_favorite(self):
        self.client.force_login(self.user)
        response = self.client.post(
            "/cars/favorites/{}/toggle/".format(self.one.pk),
            {"next": "/cars/{}/".format(self.one.slug)},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Favorite.objects.filter(user=self.user, vehicle=self.one).exists()
        )
        self.client.post(
            "/cars/favorites/{}/toggle/".format(self.one.pk),
            {"next": "/cars/{}/".format(self.one.slug)},
        )
        self.assertFalse(
            Favorite.objects.filter(user=self.user, vehicle=self.one).exists()
        )

    def test_favorite_requires_authentication(self):
        response = self.client.post("/cars/favorites/{}/toggle/".format(self.one.pk))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/account/login/", response.url)

    def test_compare_is_limited_to_three(self):
        self.client.post("/cars/compare/{}/toggle/".format(self.one.pk))
        self.client.post("/cars/compare/{}/toggle/".format(self.two.pk))
        third = Vehicle.objects.create(
            model_name="Corolla", variant="SE", year=2024, price=Decimal("70000000")
        )
        fourth = Vehicle.objects.create(
            model_name="Camry", variant="G", year=2023, price=Decimal("110000000")
        )
        self.client.post("/cars/compare/{}/toggle/".format(third.pk))
        self.client.post("/cars/compare/{}/toggle/".format(fourth.pk))
        self.assertEqual(len(self.client.session["compare"]), 3)
        response = self.client.get("/cars/compare/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "of 3 vehicles selected")

    def test_vehicle_can_be_created_edited_and_deleted_in_staff_admin(self):
        staff = User.objects.create_superuser(
            username="admincrud",
            email="admin@example.com",
            password="long-admin-password-123",
        )
        self.client.force_login(staff)
        data = {
            "model_name": "Yaris",
            "variant": "1.5 G",
            "year": "2024",
            "slug": "2024-yaris-1-5-g",
            "price": "48000000.00",
            "condition": "new",
            "availability": "available",
            "body_type": "hatchback",
            "fuel_type": "petrol",
            "transmission": "cvt",
            "engine_cc": "1500",
            "mileage_km": "0",
            "color": "White",
            "drive_type": "FWD",
            "seating_capacity": "5",
            "description": "Sample vehicle",
            "stock_quantity": "1",
        }
        data.update(
            {
                "gallery_images-TOTAL_FORMS": "1",
                "gallery_images-INITIAL_FORMS": "0",
                "gallery_images-MIN_NUM_FORMS": "0",
                "gallery_images-MAX_NUM_FORMS": "1000",
                "gallery_images-0-id": "",
                "gallery_images-0-image": "",
                "gallery_images-0-alt_text": "",
                "gallery_images-0-sort_order": "0",
            }
        )
        response = self.client.post(
            "/django-admin/vehicles/vehicle/add/", data, follow=True
        )
        self.assertEqual(response.status_code, 200)
        vehicle = Vehicle.objects.get(model_name="Yaris")
        self.assertEqual(vehicle.price, Decimal("48000000.00"))
        data["price"] = "49000000.00"
        response = self.client.post(
            "/django-admin/vehicles/vehicle/{}/change/".format(vehicle.pk),
            data,
            follow=True,
        )
        vehicle.refresh_from_db()
        self.assertEqual(vehicle.price, Decimal("49000000.00"))
        response = self.client.post(
            "/django-admin/vehicles/vehicle/{}/delete/".format(vehicle.pk),
            {"post": "yes"},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Vehicle.objects.filter(pk=vehicle.pk).exists())

    def test_gallery_image_upload_and_extension_validation(self):
        with tempfile.TemporaryDirectory() as media_dir, override_settings(
            MEDIA_ROOT=media_dir
        ):
            image_data = BytesIO()
            Image.new("RGB", (24, 16), color=(100, 120, 140)).save(
                image_data, format="JPEG"
            )
            upload = SimpleUploadedFile(
                "gallery.jpg", image_data.getvalue(), content_type="image/jpeg"
            )
            image = VehicleImage(vehicle=self.one, image=upload, alt_text="Side view")
            image.full_clean()
            image.save()
            self.assertTrue(os.path.exists(image.image.path))
            invalid = VehicleImage(
                vehicle=self.one,
                image=SimpleUploadedFile(
                    "bad.gif", b"GIF89a", content_type="image/gif"
                ),
            )
            with self.assertRaises(ValidationError):
                invalid.full_clean()
