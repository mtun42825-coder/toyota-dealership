import os
from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


def validate_vehicle_image(image):
    allowed = {".jpg", ".jpeg", ".png", ".webp"}
    ext = os.path.splitext(image.name)[1].lower()
    if ext not in allowed:
        raise ValidationError("Upload a JPG, PNG, or WEBP image.")
    if image.size > 8 * 1024 * 1024:
        raise ValidationError("Images must be 8 MB or smaller.")


class Vehicle(models.Model):
    class Condition(models.TextChoices):
        NEW = "new", "New"
        USED = "used", "Used"

    class Availability(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        SOLD = "sold", "Sold"

    class BodyType(models.TextChoices):
        SEDAN = "sedan", "Sedan"
        SUV = "suv", "SUV"
        PICKUP = "pickup", "Pickup"
        HATCHBACK = "hatchback", "Hatchback"
        MPV = "mpv", "MPV"
        VAN = "van", "Van"
        COUPE = "coupe", "Coupe"
        OTHER = "other", "Other"

    class FuelType(models.TextChoices):
        PETROL = "petrol", "Petrol"
        DIESEL = "diesel", "Diesel"
        HYBRID = "hybrid", "Hybrid"
        ELECTRIC = "electric", "Electric"
        LPG = "lpg", "LPG"

    class Transmission(models.TextChoices):
        AUTOMATIC = "automatic", "Automatic"
        MANUAL = "manual", "Manual"
        CVT = "cvt", "CVT"
        OTHER = "other", "Other"

    model_name = models.CharField(
        max_length=80, db_index=True, help_text="Example: Corolla, RAV4, Hilux"
    )
    variant = models.CharField(max_length=100, blank=True)
    year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1980), MaxValueValidator(2100)], db_index=True
    )
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        db_index=True,
    )
    condition = models.CharField(
        max_length=8, choices=Condition.choices, default=Condition.NEW, db_index=True
    )
    body_type = models.CharField(
        max_length=12, choices=BodyType.choices, default=BodyType.SEDAN, db_index=True
    )
    fuel_type = models.CharField(
        max_length=12, choices=FuelType.choices, default=FuelType.PETROL, db_index=True
    )
    transmission = models.CharField(
        max_length=12,
        choices=Transmission.choices,
        default=Transmission.AUTOMATIC,
        db_index=True,
    )
    engine_cc = models.PositiveIntegerField(
        null=True, blank=True, validators=[MaxValueValidator(20000)]
    )
    mileage_km = models.PositiveIntegerField(
        default=0,
        validators=[MaxValueValidator(2000000)],
        help_text="Odometer reading in km",
    )
    color = models.CharField(max_length=50, blank=True, db_index=True)
    drive_type = models.CharField(
        max_length=30, blank=True, help_text="Example: 4WD, AWD, FWD, RWD"
    )
    seating_capacity = models.PositiveSmallIntegerField(
        default=5, validators=[MinValueValidator(1), MaxValueValidator(20)]
    )
    description = models.TextField(blank=True)
    main_image = models.ImageField(
        upload_to="vehicles/main/", blank=True, validators=[validate_vehicle_image]
    )
    features = models.ManyToManyField(
        "VehicleFeature", blank=True, related_name="vehicles"
    )
    stock_quantity = models.PositiveIntegerField(default=1)
    availability = models.CharField(
        max_length=12,
        choices=Availability.choices,
        default=Availability.AVAILABLE,
        db_index=True,
    )
    is_featured = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["availability", "is_featured"]),
            models.Index(fields=["model_name", "year"]),
        ]

    def __str__(self):
        return "{} {} {}".format(self.year, self.model_name, self.variant).strip()

    def save(self, *args, **kwargs):
        if not self.slug:
            base = (
                slugify("{} {} {}".format(self.year, self.model_name, self.variant))[
                    :160
                ]
                or "vehicle"
            )
            candidate, number = base, 2
            while Vehicle.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = "{}-{}".format(base, number)
                number += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    @property
    def display_title(self):
        return "{} {} {}".format(self.year, self.model_name, self.variant).strip()


class VehicleFeature(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class VehicleImage(models.Model):
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="gallery_images"
    )
    image = models.ImageField(
        upload_to="vehicles/gallery/", validators=[validate_vehicle_image]
    )
    alt_text = models.CharField(max_length=160, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return "Image for {}".format(self.vehicle)


class Favorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vehicle_favorites",
    )
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="favorited_by"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "vehicle"], name="unique_user_vehicle_favorite"
            )
        ]

    def __str__(self):
        return "{} — {}".format(self.user, self.vehicle)
