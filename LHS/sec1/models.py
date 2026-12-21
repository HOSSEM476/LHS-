
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


# =====================================
# 1. RESIDENCE
# =====================================

class Residence(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        UNDER_MAINTENANCE = "under_maintenance", "Under maintenance"

    code = models.CharField(max_length=20, unique=True)

    name = models.CharField(max_length=100)

    address = models.CharField(max_length=255)

    borough = models.CharField(max_length=100)

    postcode = models.CharField(max_length=20)

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    telephone = models.CharField(max_length=20, blank=True)

    email = models.EmailField(blank=True)

    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_residences",
    )

    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"


# =====================================
# 2. BUILDING
# =====================================

class Building(models.Model):

    residence = models.ForeignKey(
        Residence,
        on_delete=models.CASCADE,
        related_name="buildings",
    )

    code = models.CharField(max_length=20)

    name = models.CharField(max_length=100)

    address = models.CharField(max_length=255, blank=True)

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["residence", "code"]

        constraints = [
            models.UniqueConstraint(
                fields=["residence", "code"],
                name="unique_building_code_per_residence",
            )
        ]

    def __str__(self):
        return f"{self.residence.code} - {self.name}"


# =====================================
# 3. FLOOR
# =====================================

class Floor(models.Model):

    building = models.ForeignKey(
        Building,
        on_delete=models.CASCADE,
        related_name="floors",
    )

    number = models.IntegerField()

    name = models.CharField(
        max_length=50,
        blank=True,
        help_text="Example: Ground floor, First floor.",
    )

    description = models.TextField(blank=True)

    class Meta:
        ordering = ["building", "number"]

        constraints = [
            models.UniqueConstraint(
                fields=["building", "number"],
                name="unique_floor_number_per_building",
            )
        ]

    def __str__(self):
        return f"{self.building.name} - Floor {self.number}"


# =====================================
# 4. FLAT
# =====================================

class Flat(models.Model):

    floor = models.ForeignKey(
        Floor,
        on_delete=models.CASCADE,
        related_name="flats",
    )

    flat_number = models.CharField(max_length=20)

    description = models.TextField(blank=True)

    capacity = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["floor", "flat_number"]

        constraints = [
            models.UniqueConstraint(
                fields=["floor", "flat_number"],
                name="unique_flat_number_per_floor",
            )
        ]

    def __str__(self):
        return f"{self.floor} - Flat {self.flat_number}"

