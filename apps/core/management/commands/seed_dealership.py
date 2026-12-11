from pathlib import Path
from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from apps.core.models import DealershipSettings, FAQ
from apps.vehicles.models import Vehicle, VehicleFeature, VehicleImage


class Command(BaseCommand):
    help = "Load editable example Toyota inventory and basic dealership FAQ content."

    def handle(self, *args, **options):
        DealershipSettings.current()
        feature_names = [
            "Bluetooth connectivity",
            "Reverse camera",
            "Smart key",
            "Cruise control",
            "Apple CarPlay / Android Auto",
            "Toyota Safety Sense",
            "Parking sensors",
            "Leather-trimmed seats",
            "Alloy wheels",
            "Dual-zone climate control",
        ]
        features = {
            name: VehicleFeature.objects.get_or_create(name=name)[0]
            for name in feature_names
        }
        rows = [
            (
                "Corolla",
                "1.8 Sport",
                2024,
                71500000,
                "new",
                "sedan",
                "petrol",
                "automatic",
                1800,
                0,
                "Silver",
                "FWD",
                5,
                "toyota-corolla.webp",
                ["Bluetooth connectivity", "Reverse camera", "Cruise control"],
                True,
            ),
            (
                "Camry",
                "2.5 G",
                2023,
                112000000,
                "used",
                "sedan",
                "petrol",
                "automatic",
                2500,
                12500,
                "Pearl White",
                "FWD",
                5,
                "toyota-corolla.webp",
                ["Smart key", "Leather-trimmed seats", "Dual-zone climate control"],
                True,
            ),
            (
                "Prius",
                "1.8 Hybrid",
                2022,
                86500000,
                "used",
                "hatchback",
                "hybrid",
                "cvt",
                1800,
                18400,
                "Graphite",
                "FWD",
                5,
                "toyota-corolla.webp",
                ["Bluetooth connectivity", "Smart key", "Reverse camera"],
                False,
            ),
            (
                "Yaris",
                "1.5 G",
                2021,
                46500000,
                "used",
                "hatchback",
                "petrol",
                "cvt",
                1500,
                27000,
                "Red",
                "FWD",
                5,
                "toyota-corolla.webp",
                ["Bluetooth connectivity", "Parking sensors"],
                False,
            ),
            (
                "Vios",
                "1.5 Premium",
                2023,
                59800000,
                "new",
                "sedan",
                "petrol",
                "cvt",
                1500,
                0,
                "White",
                "FWD",
                5,
                "toyota-corolla.webp",
                ["Smart key", "Reverse camera", "Cruise control"],
                False,
            ),
            (
                "Hilux",
                "GR Sport",
                2024,
                148000000,
                "new",
                "pickup",
                "diesel",
                "automatic",
                2800,
                0,
                "Emotional Red",
                "4WD",
                5,
                "toyota-hilux.webp",
                ["Toyota Safety Sense", "Parking sensors", "Alloy wheels"],
                True,
            ),
            (
                "Hilux",
                "Double Cab 2.8",
                2022,
                127000000,
                "used",
                "pickup",
                "diesel",
                "automatic",
                2800,
                31000,
                "Dark Grey",
                "4WD",
                5,
                "toyota-hilux-gallery.jpg",
                ["Bluetooth connectivity", "Reverse camera", "Alloy wheels"],
                False,
            ),
            (
                "Fortuner",
                "2.8 VRZ",
                2023,
                166000000,
                "used",
                "suv",
                "diesel",
                "automatic",
                2800,
                21800,
                "Black",
                "4WD",
                7,
                "toyota-hilux.webp",
                ["Toyota Safety Sense", "Leather-trimmed seats", "Parking sensors"],
                True,
            ),
            (
                "Land Cruiser",
                "300 ZX",
                2022,
                395000000,
                "used",
                "suv",
                "petrol",
                "automatic",
                3445,
                16300,
                "Black",
                "4WD",
                7,
                "toyota-hilux.webp",
                ["Toyota Safety Sense", "Smart key", "Dual-zone climate control"],
                False,
            ),
            (
                "Prado",
                "2.8 TX-L",
                2021,
                245000000,
                "used",
                "suv",
                "diesel",
                "automatic",
                2800,
                35500,
                "Silver",
                "4WD",
                7,
                "toyota-hilux.webp",
                ["Reverse camera", "Parking sensors", "Alloy wheels"],
                False,
            ),
            (
                "RAV4",
                "2.5 Adventure",
                2024,
                139000000,
                "new",
                "suv",
                "petrol",
                "automatic",
                2500,
                0,
                "Silver Sky",
                "AWD",
                5,
                "toyota-rav4.jpg",
                ["Toyota Safety Sense", "Apple CarPlay / Android Auto", "Smart key"],
                True,
            ),
            (
                "RAV4",
                "2.5 Hybrid XLE",
                2023,
                126000000,
                "used",
                "suv",
                "hybrid",
                "cvt",
                2500,
                14500,
                "Mint",
                "AWD",
                5,
                "toyota-rav4-gallery.jpg",
                ["Bluetooth connectivity", "Cruise control", "Reverse camera"],
                False,
            ),
            (
                "Harrier",
                "2.0 Z Leather",
                2022,
                152000000,
                "used",
                "suv",
                "petrol",
                "cvt",
                2000,
                18900,
                "Pearl White",
                "FWD",
                5,
                "toyota-rav4.jpg",
                ["Leather-trimmed seats", "Smart key", "Dual-zone climate control"],
                False,
            ),
            (
                "Alphard",
                "2.5 S C Package",
                2023,
                198000000,
                "used",
                "mpv",
                "petrol",
                "cvt",
                2500,
                12100,
                "Black",
                "FWD",
                7,
                "toyota-rav4.jpg",
                ["Leather-trimmed seats", "Smart key", "Dual-zone climate control"],
                True,
            ),
            (
                "Hiace",
                "2.8 Commuter",
                2022,
                118000000,
                "used",
                "van",
                "diesel",
                "automatic",
                2800,
                26500,
                "White",
                "RWD",
                12,
                "toyota-hilux-gallery.jpg",
                ["Bluetooth connectivity", "Reverse camera", "Parking sensors"],
                False,
            ),
            (
                "Rush",
                "1.5 G",
                2023,
                78500000,
                "new",
                "suv",
                "petrol",
                "automatic",
                1500,
                0,
                "Silver",
                "RWD",
                7,
                "toyota-rav4-gallery.jpg",
                ["Bluetooth connectivity", "Reverse camera", "Smart key"],
                False,
            ),
            (
                "Raize",
                "1.0 Turbo Z",
                2024,
                68500000,
                "new",
                "suv",
                "petrol",
                "cvt",
                1000,
                0,
                "Red",
                "FWD",
                5,
                "toyota-rav4-gallery.jpg",
                ["Apple CarPlay / Android Auto", "Smart key", "Reverse camera"],
                False,
            ),
            (
                "Crown",
                "2.5 Hybrid RS",
                2023,
                185000000,
                "used",
                "sedan",
                "hybrid",
                "cvt",
                2500,
                9400,
                "Graphite",
                "AWD",
                5,
                "toyota-corolla.webp",
                ["Toyota Safety Sense", "Smart key", "Leather-trimmed seats"],
                False,
            ),
        ]
        image_root = Path(settings.MEDIA_ROOT) / "vehicles"
        created_count = 0
        for (
            model,
            variant,
            year,
            price,
            condition,
            body,
            fuel,
            transmission,
            engine,
            mileage,
            color,
            drive,
            seats,
            filename,
            feature_list,
            featured,
        ) in rows:
            vehicle, created = Vehicle.objects.get_or_create(
                model_name=model,
                variant=variant,
                year=year,
                defaults={
                    "price": price,
                    "condition": condition,
                    "body_type": body,
                    "fuel_type": fuel,
                    "transmission": transmission,
                    "engine_cc": engine,
                    "mileage_km": mileage,
                    "color": color,
                    "drive_type": drive,
                    "seating_capacity": seats,
                    "stock_quantity": 1,
                    "availability": Vehicle.Availability.AVAILABLE,
                    "is_featured": featured,
                    "description": "Sample listing for the {} {}. Contact our team to verify current availability, specifications, condition and pricing before making a decision.".format(
                        year, model
                    ),
                },
            )
            if created:
                created_count += 1
            source = image_root / filename
            if not vehicle.main_image and source.exists():
                with source.open("rb") as stream:
                    vehicle.main_image.save(
                        filename, File(stream, name=filename), save=True
                    )
            vehicle.features.set([features[name] for name in feature_list])
        gallery_samples = [
            (
                ("Hilux", "GR Sport", 2024),
                "toyota-hilux-gallery.jpg",
                "Hilux sample gallery photo",
            ),
            (
                ("RAV4", "2.5 Adventure", 2024),
                "toyota-rav4-gallery.jpg",
                "RAV4 sample gallery photo",
            ),
        ]
        for vehicle_key, filename, alt_text in gallery_samples:
            vehicle = Vehicle.objects.get(
                model_name=vehicle_key[0], variant=vehicle_key[1], year=vehicle_key[2]
            )
            source = image_root / filename
            if source.exists() and not vehicle.gallery_images.exists():
                with source.open("rb") as stream:
                    gallery_image = VehicleImage(
                        vehicle=vehicle, alt_text=alt_text, sort_order=1
                    )
                    gallery_image.image.save(
                        filename, File(stream, name=filename), save=True
                    )
        faqs = [
            (
                "Can I arrange a test drive?",
                "Yes. Open a vehicle detail page and choose Book a test drive. Sign in to submit a preferred date and time; our team will contact you to confirm the appointment.",
            ),
            (
                "Are the prices and specifications final?",
                "Listings are examples of current inventory information. Please contact us to confirm the latest price, availability, vehicle condition, and specifications before purchase.",
            ),
            (
                "Can I compare different vehicles?",
                "Yes. Select Compare on up to three vehicles to review their key specifications side by side.",
            ),
            (
                "Can I ask about financing?",
                "Use the installment calculator for an estimate only. Any actual financing offer, eligibility, fees, and repayment amounts must be confirmed by the lender.",
            ),
            (
                "How do I save vehicles?",
                "Create an account or sign in, then use the heart button on a vehicle card or detail page to save it to your favorites.",
            ),
        ]
        for index, (question, answer) in enumerate(faqs):
            FAQ.objects.get_or_create(
                question=question,
                defaults={
                    "answer": answer,
                    "sort_order": index + 1,
                    "is_published": True,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(
                "Seed data ready: {} new sample vehicles; {} total vehicles.".format(
                    created_count, Vehicle.objects.count()
                )
            )
        )
        self.stdout.write(
            "Sample prices/specifications and reused supplied photos must be verified or replaced before publishing."
        )
