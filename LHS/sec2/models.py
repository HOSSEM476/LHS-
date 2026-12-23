from django.conf import settings
from django.core.validators import MinValueValidator
#It checks that a value is not smaller than a specified minimum.
from django.db import models, transaction
from django.core.exceptions import ValidationError
from decimal import Decimal
import math

class AccommodationUnit(models.Model):
    """Paragraph 1: Core bookable accommodation record in the Section 2 app."""

    #tells Django that this class contains predefined text choices for a model field.
    class UnitType(models.TextChoices):
        SINGLE_ROOM = "single_room", "Single room"
        ENSUITE_ROOM = "ensuite_room", "En-suite room"
        STUDIO = "studio", "Independent studio"
        SHARED_FLAT_ROOM = "shared_flat_room", "Room in shared flat"
        WHOLE_FLAT = "whole_flat", "Whole flat"

    code = models.CharField(max_length=40, unique=True)

    # Location hierarchy (foreign keys to your Section 1 reference app)
    residence = models.ForeignKey("sec1.Residence",on_delete=models.PROTECT,related_name="accommodation_units",)
    
    building = models.ForeignKey("sec1.Building",on_delete=models.PROTECT,related_name="accommodation_units",null=True,blank=True,)
    
    floor = models.ForeignKey("sec1.Floor",on_delete=models.PROTECT,related_name="accommodation_units",null=True,blank=True,)
    
    flat = models.ForeignKey("sec1.Flat",on_delete=models.PROTECT,related_name="accommodation_units",null=True,blank=True,help_text="Populate when this unit is a room inside a shared flat.",)

    unit_number = models.CharField(max_length=30,help_text="Room or flat number within the building/floor.",)
    
    unit_type = models.CharField(max_length=30, choices=UnitType.choices)
    
    #Specifies the maximum number of students the accommodation unit can accommodate
    capacity = models.PositiveSmallIntegerField(default=1,validators=[MinValueValidator(1)],)
    
    #Stores the approximate surface area of the accommodation unit in square metres
    indicative_area_sqm = models.DecimalField(max_digits=6,decimal_places=2,null=True,blank=True,)

    #may change it , create seperate Facility model 
    facilities = models.TextField(blank=True,help_text="Shared/unit facilities (or M2M to a Facility model in Section 1).",)
    
    furniture = models.TextField(blank=True, help_text="Bed, desk, wardrobe, kitchenette items, etc.",)
    
    #Stores additional information about accessibility for students with specific mobility or accessibility requirements.
    accessibility_notes = models.TextField(blank=True)

    has_step_free_access = models.BooleanField(default=False)
    
    has_private_bathroom = models.BooleanField(default=False)

    description = models.TextField(blank=True)
    
    #Stores the indicative base price of the accommodation
    reference_rate = models.DecimalField(max_digits=8,decimal_places=2,validators=[MinValueValidator(0)],help_text="Indicative baseline rate before period/rate-card overrides.",)

    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    updated_at = models.DateTimeField(auto_now=True)

    available_from = models.DateField(null=True,blank=True, help_text="Earliest date from which this unit can be offered.",)

#The Meta class is an internal configuration class inside a Django model.
#It doesn't represent a database table or create new objects. Instead, it tells Django how to manage the AccommodationUnit model

    class Meta:
        #(__) allow you to access fields through relationships
        ordering = ["residence__code", "code"]
        constraints = [
        #This defines a rule that the database must enforce. UniqueConstraint means that a particular combination of field values must be unique.
            models.UniqueConstraint(
                fields=["residence", "building", "floor", "unit_number"],
                name="unique_unit_number_per_location",
            )
        ]
        
    #define how an object is displayed as text
    def __str__(self) -> str:
        return f"{self.code} ({self.get_unit_type_display()})"


    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        TEMPORARILY_RESERVED = "temporarily_reserved", "Temporarily reserved"
        OCCUPIED = "occupied", "Occupied"
        BEING_PREPARED = "being_prepared", "Being prepared"
        UNDER_MAINTENANCE = "under_maintenance", "Under maintenance"
        UNAVAILABLE = "unavailable", "Unavailable"

    current_status = models.CharField( max_length=30,choices=Status.choices,default=Status.AVAILABLE,)
    
    def change_status(self, new_status, changed_by=None, reason=""):
        """Update the unit's status and log the change in history."""
        if new_status == self.current_status:
            return None

        old_status = self.current_status
        with transaction.atomic():
            self.current_status = new_status
            self.save(update_fields=["current_status", "updated_at"])
            return AccommodationStatusHistory.objects.create(unit=self,previous_status=old_status,new_status=new_status,changed_by=changed_by,reason=reason,)

    
#each Accommodation has multiple photos
class AccommodationPhoto(models.Model):
    """Photos attached to an accommodation record."""

    unit = models.ForeignKey(AccommodationUnit,on_delete=models.CASCADE,related_name="photos",)
    image = models.ImageField(upload_to="accommodation_units/%Y/%m/")
    caption = models.CharField(max_length=160, blank=True)
    #This identifies the main photo of an accommodation unit
    is_primary = models.BooleanField(default=False)
    #This controls the order in which photos are displayed.
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["-is_primary", "sort_order", "id"]

    def __str__(self) -> str:
        return f"Photo for {self.unit.code}"


class AccommodationStatusHistory(models.Model):
    """Audit log retaining every status change for an accommodation unit."""

    unit = models.ForeignKey(AccommodationUnit,on_delete=models.CASCADE,related_name="status_history",)
    previous_status = models.CharField(max_length=30,choices=AccommodationUnit.Status.choices,null=True,blank=True,help_text="Empty for the very first status recorded.",)
    new_status = models.CharField(max_length=30,choices=AccommodationUnit.Status.choices,)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True,related_name="accommodation_status_changes",)
    reason = models.TextField(blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at", "-id"]
        verbose_name_plural = "Accommodation status histories"

    def __str__(self) -> str:
        old = self.get_previous_status_display() or "None"
        return f"{self.unit.code}: {old} -> {self.get_new_status_display()}"


class BookingPeriod(models.Model):
    """Allowed booking periods for an accommodation unit."""

    unit = models.ForeignKey(AccommodationUnit,on_delete=models.CASCADE,related_name="booking_periods",)
    label = models.CharField( max_length=100,blank=True,help_text="Optional name, e.g. 'Academic Year 2026/27' or 'Summer Stay'.",)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["unit", "start_date"]

    def clean(self):
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError("End date must be after start date.")

    def __str__(self) -> str:
        title = f" ({self.label})" if self.label else ""
        return f"{self.unit.code}{title}: {self.start_date} to {self.end_date}"

class UnavailabilityPeriod(models.Model):
    """Blocked dates when a unit cannot be offered (repairs, maintenance, etc.)."""

    class Reason(models.TextChoices):
        MAINTENANCE = "maintenance", "Maintenance"
        REPAIR = "repair", "Repair"
        CLEANING = "cleaning", "Deep cleaning / preparation"
        OTHER = "other", "Other"

    unit = models.ForeignKey(AccommodationUnit,on_delete=models.CASCADE,related_name="unavailability_periods",)
    reason_type = models.CharField(max_length=20,choices=Reason.choices,default=Reason.MAINTENANCE,)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["unit", "start_date"]

    def clean(self):
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError("End date must be after start date.")

    def __str__(self) -> str:
        return (
            f"{self.unit.code} - {self.get_reason_type_display()}: "
            f"{self.start_date} to {self.end_date}"
        )


class IncludedBill(models.Model):
    """Types of bills that can be included in an accommodation rate."""

    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class AccommodationRate(models.Model):
    """Price rules for accommodation units."""

    class PeriodUnit(models.TextChoices):
        WEEKLY = "weekly", "Per week"
        MONTHLY = "monthly", "Per month"
        CUSTOM = "custom", "Defined period"

    # The residence to which this rate applies
    residence = models.ForeignKey("sec1.Residence", on_delete=models.PROTECT,related_name="accommodation_rates",)

    # The type of accommodation covered by this rate
    unit_type = models.CharField(max_length=30,choices=AccommodationUnit.UnitType.choices,)

    # How the price is calculated
    period_unit = models.CharField(max_length=20,choices=PeriodUnit.choices,default=PeriodUnit.MONTHLY,)

    # Number of days, only used for custom periods
    custom_period_days = models.PositiveSmallIntegerField(null=True,blank=True,validators=[MinValueValidator(1)],)

    # Price for the selected period
    amount = models.DecimalField(max_digits=8,decimal_places=2,validators=[MinValueValidator(0)],)

    # Dates during which this rate is applicable
    start_date = models.DateField()
    end_date = models.DateField()

    # Bills included in this rate
    included_bills = models.ManyToManyField(IncludedBill,blank=True,related_name="accommodation_rates",)

    # Security deposit, separate from the accommodation price
    security_deposit = models.DecimalField(max_digits=8,decimal_places=2,default=0,validators=[MinValueValidator(0)],)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["residence__code", "unit_type", "start_date"]

    def clean(self):
        # Check that the end date is after the start date
        if self.start_date and self.end_date:
            if self.end_date <= self.start_date:
                raise ValidationError("The end date must be after the start date.")

        # Custom periods must have a duration
        if self.period_unit == self.PeriodUnit.CUSTOM:
            if not self.custom_period_days:
                raise ValidationError("You must specify the number of days for a custom period.")

        # Weekly and monthly rates do not need a custom duration
        elif self.custom_period_days is not None:
            raise ValidationError("Custom period days should only be used with a custom rate.")

        
    def __str__(self):
        return (
            f"{self.residence} - "
            f"{self.get_unit_type_display()} - "
            f"{self.amount} ({self.get_period_unit_display()})"
        )

# Inside AccommodationRate:
    def estimate_cost(self, stay_days):
        if stay_days <= 0:
            raise ValidationError("Length of stay must be at least 1 day.")

        if self.period_unit == self.PeriodUnit.WEEKLY:
            period_days = 7
            unit_label = "week(s)"
        elif self.period_unit == self.PeriodUnit.MONTHLY:
            period_days = 30
            unit_label = "month(s)"
        else:
            period_days = self.custom_period_days
            unit_label = f"period(s) of {period_days} day(s)"

        billable_periods = math.ceil(stay_days / period_days)
        estimated_rent = self.amount * Decimal(billable_periods)

        return {
        "rate_per_period": self.amount,
        "period_unit": self.get_period_unit_display(),
        "unit_label": unit_label,
        "billable_periods": billable_periods,
        "estimated_rent": estimated_rent,
        "security_deposit": self.security_deposit,
        "included_bills": list(self.included_bills.values_list("name", flat=True)),}
    
