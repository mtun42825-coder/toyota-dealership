from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class DealershipSettings(models.Model):
    business_name = models.CharField(max_length=120, default="Northstar Motors")
    tagline = models.CharField(max_length=180, default="Find the drive that moves you.")
    hero_headline = models.CharField(
        max_length=180, default="Find your perfect Toyota."
    )
    hero_description = models.CharField(
        max_length=300,
        default="Explore a hand-picked collection of dependable Toyota vehicles, with a personal buying experience from first look to keys in hand.",
    )
    currency_code = models.CharField(max_length=3, default="MMK")
    currency_symbol = models.CharField(max_length=8, default="Ks")
    phone = models.CharField(max_length=40, default="+95 9 000 000 000")
    email = models.EmailField(default="hello@example.com")
    address = models.CharField(max_length=240, default="Yangon, Myanmar")
    business_hours = models.CharField(
        max_length=160, default="Mon–Sat, 9:00 AM–6:00 PM"
    )
    map_query = models.CharField(max_length=240, default="Yangon, Myanmar")
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Dealership settings"
        verbose_name_plural = "Dealership settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def current(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return self.business_name


class Testimonial(models.Model):
    customer_name = models.CharField(max_length=100)
    location = models.CharField(max_length=100, blank=True)
    quote = models.TextField()
    rating = models.PositiveSmallIntegerField(
        default=5, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return "{} ({} stars)".format(self.customer_name, self.rating)


class FAQ(models.Model):
    question = models.CharField(max_length=240)
    answer = models.TextField()
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class CustomerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="customer_profile",
    )
    phone = models.CharField(max_length=40, blank=True)
    preferred_language = models.CharField(
        max_length=2, choices=[("en", "English"), ("my", "မြန်မာ")], default="en"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Profile: {}".format(self.user)
