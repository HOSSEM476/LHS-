
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError


<<<<<<< HEAD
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

=======
# Stores academic terms/sessions to group student
# profiles and filter records by period; fields are a design extension of Sec. 1 & 3.1.
class AcademicPeriod(models.Model):

    id_period = models.AutoField(primary_key=True)

    # Stores the academic period name (example: 2026/2027)
    label = models.CharField(max_length=100)

    start_date = models.DateField()

    end_date = models.DateField()


    class Meta:
        db_table = "ACADEMIC_PERIOD"

        constraints = [
        models.CheckConstraint(
            condition=models.Q(end_date__gt=models.F("start_date")),
            name="academic_period_valid_dates"
        )
        ]



    def __str__(self):
        return self.label

class University(models.Model):

    id_university = models.AutoField(primary_key=True)

    # Stores the university name
    name = models.CharField(max_length=200)

    # Stores the university address
    address = models.TextField()

    # Stores the university website URL
    website = models.URLField(max_length=255)


    class Meta:
        db_table = "UNIVERSITY"


    def __str__(self):
        return self.name

class Residence(models.Model):

   
    id_residence = models.AutoField(primary_key=True)

    # Unique code used to identify the residence (example: RES001)
    code = models.CharField(max_length=20, unique=True)

    # Stores the residence name
    name = models.CharField(max_length=150)

    # Stores the full address of the residence
    address = models.TextField()

    # Stores the London borough (example: Camden, Greenwich)
    borough = models.CharField(max_length=100)

    # Stores the postal code of the residence
    postcode = models.CharField(max_length=20)

    # Stores geographical latitude, optional according to the specifications
>>>>>>> ec6966a5098b3a896f8de01343d969bba5293b0f
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
<<<<<<< HEAD
        blank=True,
    )

=======
        blank=True
    )

    # Stores geographical longitude, optional according to the specifications
>>>>>>> ec6966a5098b3a896f8de01343d969bba5293b0f
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
<<<<<<< HEAD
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
=======
        blank=True
    )

    # Stores the residence telephone number
    phone = models.CharField(max_length=20)

    # Stores the residence email address
    email = models.EmailField()

    # Stores the current status of the residence
    # Example: Active, Inactive, Under Maintenance
    status = models.CharField(max_length=50)

    # Foreign key connecting RESIDENCE to USER
    # One manager can manage multiple residences
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_column="id_manager",
        related_name="residences",
        null=True,
        blank=True
    )
    class Meta:
        db_table = "RESIDENCE"

    def clean(self):
        from account.models import User
        if self.manager_id is not None:
            if self.manager.role != User.Role.RESIDENCE_MANAGER:
                raise ValidationError({
                "manager": "The selected user must be a Residence Manager."
            })

    def __str__(self):
        return self.name

class Building(models.Model):

    
    id_building = models.AutoField(primary_key=True)

    # Stores the building name (example: Building A, Building B)
    name = models.CharField(max_length=100)

    # Foreign key connecting BUILDING to RESIDENCE
    # One residence can contain multiple buildings
    residence = models.ForeignKey(
        Residence,
        on_delete=models.PROTECT,   # Prevents deleting a residence containing buildings
        db_column="id_residence",   # Foreign key column name in the database
        related_name="buildings"    # Allows residence.buildings.all()
    )

    class Meta:
        db_table = "BUILDING"

    def __str__(self):
        return self.name

class Floor(models.Model):

    
    id_floor = models.AutoField(primary_key=True)

    # Stores the floor number (example: 0 = Ground floor, 1 = First floor)
    floor_number = models.IntegerField()

    # Foreign key connecting FLOOR to BUILDING
    # One building can contain multiple floors
    building = models.ForeignKey(
        Building,
        on_delete=models.PROTECT,  # Prevents deleting a building containing floors
        db_column="id_building",   # Foreign key column name in the database
        related_name="floors"      # Allows building.floors.all()
    )

    class Meta:
        db_table = "FLOOR"

        # Prevents two floors in the same building from having the same number
        constraints = [
            models.UniqueConstraint(
                fields=["building", "floor_number"],
                name="unique_floor_per_building"
>>>>>>> ec6966a5098b3a896f8de01343d969bba5293b0f
            )
        ]

    def __str__(self):
<<<<<<< HEAD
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
=======
        return f"Floor {self.floor_number} - {self.building.name}"

class Flat(models.Model):

   
    id_flat = models.AutoField(primary_key=True)

    # Stores the flat number (example: 101, 102, A01)
    flat_number = models.CharField(max_length=20)

    # Foreign key connecting FLAT to FLOOR
    # One floor can contain multiple flats
    floor = models.ForeignKey(
        Floor,
        on_delete=models.PROTECT,  # Prevents deleting a floor containing flats
        db_column="id_floor",      # Foreign key column name in the database
        related_name="flats"       # Allows floor.flats.all()
    )

    class Meta:
        db_table = "FLAT"

        # Prevents two flats on the same floor from having the same number
        constraints = [
            models.UniqueConstraint(
                fields=["floor", "flat_number"],
                name="unique_flat_per_floor"
>>>>>>> ec6966a5098b3a896f8de01343d969bba5293b0f
            )
        ]

    def __str__(self):
<<<<<<< HEAD
        return f"{self.floor} - Flat {self.flat_number}"

=======
        return f"Flat {self.flat_number} - Floor {self.floor.floor_number}"

# Catalog of unit categories (single, en-suite, studio, shared flat) with default
# capacity, area, bathroom, furniture/accessibility specs, and included services (Sec. 1)
class AccommodationType(models.Model):

   
    id_type = models.AutoField(primary_key=True)

    # Stores the accommodation type (example: Single Room, Studio, Shared Flat)
    label = models.CharField(max_length=100, unique=True)

    # Maximum number of students that can occupy this accommodation type
    capacity = models.PositiveIntegerField()

    # Approximate floor area in square meters (example: 18.50 m²)
    indicative_area = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    # Indicates whether the accommodation has a private bathroom
    # True = Yes, False = No
    private_bathroom = models.BooleanField(default=False)

    # Stores included services (example: Wi-Fi, Heating, Electricity)
    included_services = models.TextField()

    class Meta:
        db_table = "ACCOMMODATION_TYPE"

    def __str__(self):
        return self.label



class Room(models.Model):

    id_room = models.AutoField(primary_key=True)

    # Stores the room number (example: 101, 102, A01)
    room_number = models.CharField(max_length=20)

    # Stores the room area in square meters (example: 18.50)
    floor_area = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    # Stores furniture information (example: Bed, Desk, Wardrobe)
    furniture = models.TextField()

    # Stores accessibility information (example: Wheelchair accessible)
    accessibility = models.TextField()

    # Stores the current room status
    # Example: Available, Occupied, Reserved, Under Maintenance
    status = models.CharField(max_length=50)

    # Foreign key connecting ROOM to FLOOR
    # One floor can contain multiple rooms
    floor = models.ForeignKey(
        Floor,
        on_delete=models.PROTECT,  # Prevents deleting a floor containing rooms
        db_column="id_floor",      # Foreign key column name in the database
        related_name="rooms"       # Allows floor.rooms.all()
    )

    # Foreign key connecting ROOM to ACCOMMODATION_TYPE
    # Multiple rooms can have the same accommodation type
    accommodation_type = models.ForeignKey(
        AccommodationType,
        on_delete=models.PROTECT,       # Prevents deleting a type assigned to rooms
        db_column="id_type",            # Foreign key column name in the database
        related_name="rooms"            # Allows accommodation_type.rooms.all()
    )

    # Foreign key connecting ROOM to FLAT
    # A room may belong to a flat or exist independently
    flat = models.ForeignKey(
        Flat,
        on_delete=models.PROTECT,  # Prevents deleting a flat containing rooms
        db_column="id_flat",       # Foreign key column name in the database
        related_name="rooms",      # Allows flat.rooms.all()
        null=True,                 # Allows NULL in the database (Rule 3)
        blank=True                 # Flat is optional in Django forms
    )

    class Meta:
        db_table = "ROOM"

    def clean(self):
        # Check if the room belongs to a flat
        if self.flat_id is not None and self.floor_id is not None:

            # Verify that the flat belongs to the same floor
            if self.flat.floor_id != self.floor_id:

                raise ValidationError({
                    "flat": "The flat must belong to the same floor as the room."
                })


    def __str__(self):
        return f"Room {self.room_number}"


class SharedFacility(models.Model):

    id_facility = models.AutoField(primary_key=True)

    # Stores the facility name (example: Study Room A)
    name = models.CharField(max_length=150)

    # Stores the facility type (example: Laundry, Gym, Study Room)
    type = models.CharField(max_length=100)

    # Foreign key connecting SHARED_FACILITY to RESIDENCE
    # One residence can have multiple shared facilities
    residence = models.ForeignKey(
        Residence,
        on_delete=models.PROTECT,  # Prevents deleting a residence containing facilities
        db_column="id_residence",  # Foreign key column name in the database
        related_name="facilities"  # Allows residence.facilities.all()
    )

    class Meta:
        db_table = "SHARED_FACILITY"

    def __str__(self):
        return self.name




class Pricing(models.Model):

    id_pricing = models.AutoField(primary_key=True)

    # Stores the accommodation price (example: 250.00)
    rate = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    # Defines whether the rate is weekly or monthly
    RATE_UNITS = [
        ("WEEK", "Weekly"),
        ("MONTH", "Monthly"),
    ]

    # Stores the rate unit (example: WEEK or MONTH)
    rate_unit = models.CharField(
        max_length=10,
        choices=RATE_UNITS
    )

    # Starting date when this pricing becomes applicable
    start_date = models.DateField()

    # Ending date when this pricing stops being applicable
    end_date = models.DateField()

    # Indicates whether utility bills are included in the price
    # True = Bills included, False = Bills not included
    bills_included = models.BooleanField(default=False)

    # Stores the discount percentage (example: 10.00 = 10%)
    discount = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )

    # Stores conditions required to obtain the discount
    # Example: Discount available for bookings longer than 6 months
    conditions = models.TextField(blank=True)

    # Foreign key connecting PRICING to RESIDENCE
    # One residence can have multiple pricing records
    residence = models.ForeignKey(
        Residence,
        on_delete=models.PROTECT,  # Prevents deleting a residence used in pricing
        db_column="id_residence",  # Foreign key column name in the database
        related_name="pricings"    # Allows residence.pricings.all()
    )

    # Foreign key connecting PRICING to ACCOMMODATION_TYPE
    # One accommodation type can have multiple pricing records
    accommodation_type = models.ForeignKey(
        AccommodationType,
        on_delete=models.PROTECT,       # Prevents deleting a type used in pricing
        db_column="id_type",            # Foreign key column name in the database
        related_name="pricings"         # Allows accommodation_type.pricings.all()
    )

    class Meta:
        db_table = "PRICING"

        constraints = [

        # End date must not be before start date
        models.CheckConstraint(
            condition=models.Q(end_date__gte=models.F("start_date")),
            name="pricing_valid_dates"
        ),

        # Rental rate cannot be negative
        models.CheckConstraint(
            condition=models.Q(rate__gte=0),
            name="pricing_positive_rate"
        ),

        # Discount must be between 0 and 100
        models.CheckConstraint(
            condition=models.Q(discount__gte=0) &
                      models.Q(discount__lte=100),
            name="pricing_valid_discount"
        )
        ]

    def __str__(self):
        return f"{self.residence.name} - {self.accommodation_type.label} - {self.rate}"


class Student(models.Model):

    # Primary key, automatically generated by Django
    id_student = models.AutoField(primary_key=True)

    # Stores the student's first name
    first_name = models.CharField(max_length=100)

    # Stores the student's last name
    last_name = models.CharField(max_length=100)

    # Stores the student's email address
    email = models.EmailField()

    # Stores the student's telephone number
    phone = models.CharField(max_length=20)

    # Stores the student's current address
    address = models.TextField()

    # Stores the student number assigned by the university
    student_number = models.CharField(max_length=50)

    # Stores the student's course or academic programme
    course = models.CharField(max_length=150)

    # Stores the student's study level (example: Bachelor, Master, PhD)
    study_level = models.CharField(max_length=50)

    # Stores the starting date of the student's course
    course_start_date = models.DateField()

    # Stores the intended arrival date in London
    arrival_date = models.DateField()

    # Stores the emergency contact's full name
    emergency_contact_name = models.CharField(max_length=150)

    # Stores the emergency contact's telephone number
    emergency_contact_phone = models.CharField(max_length=20)

    # Foreign key connecting STUDENT to UNIVERSITY
    # One university can have multiple students
    university = models.ForeignKey(
        University,
        on_delete=models.PROTECT,     # Prevents deleting a university referenced by students
        db_column="id_university",    # Foreign key column name in the database
        related_name="students"       # Allows university.students.all()
    )

    # Foreign key connecting STUDENT to ACADEMIC_PERIOD
    # One academic period can have multiple students
    period = models.ForeignKey(
        AcademicPeriod,
        on_delete=models.PROTECT,  # Prevents deleting an academic period used by students
        db_column="id_period",     # Foreign key column name in the database
        related_name="students"    # Allows period.students.all()
    )

    # Foreign key connecting STUDENT to USER
    # Links the student's profile to a user account
    # One user account can have at most one student profile
    # Each student profile is linked to one authentication account
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_column="id_user",
        related_name="student_profile"
    )

    class Meta:
        db_table = "STUDENT"

    def clean(self):
        from account.models import User
        if self.user_id is not None and self.user.role != User.Role.STUDENT:
            raise ValidationError({"user": "The selected user must have the Student role."})

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
class Guarantor(models.Model):

    # Primary key, automatically generated by Django
    id_guarantor = models.AutoField(primary_key=True)

    # Stores the guarantor's first name
    first_name = models.CharField(max_length=100)

    # Stores the guarantor's last name
    last_name = models.CharField(max_length=100)

    # Stores the guarantor's address
    address = models.TextField()

    # Stores the guarantor's telephone number
    phone = models.CharField(max_length=20)

    # Stores the guarantor's email address
    email = models.EmailField()

    class Meta:
        db_table = "GUARANTOR"

    def __str__(self):
        return f"{self.first_name} {self.last_name}"



class Guarantees(models.Model):

    # Foreign key connecting GUARANTEES to STUDENT
    # One student can have multiple guarantors
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,  # Deletes the relationship if the student is deleted
        db_column="id_student",     # Foreign key column name in the database
        related_name="guarantees"   # Allows student.guarantees.all()
    )

    # Foreign key connecting GUARANTEES to GUARANTOR
    # One guarantor can guarantee multiple students
    guarantor = models.ForeignKey(
        Guarantor,
        on_delete=models.CASCADE,  # Deletes the relationship if the guarantor is deleted
        db_column="id_guarantor",   # Foreign key column name in the database
        related_name="guarantees"   # Allows guarantor.guarantees.all()
    )

    # Composite primary key using both foreign keys
    # Prevents duplicate student-guarantor relationships
    pk = models.CompositePrimaryKey(
        "student_id",
        "guarantor_id"
    )

    # Stores the guarantor's relationship to the student
    # Example: Father, Mother, Guardian, Other
    relationship = models.CharField(max_length=50)

    # Stores the verification status of the guarantee
    # Example: Pending, Verified, Rejected
    verification_status = models.CharField(max_length=50)

    class Meta:
        db_table = "GUARANTEES"
        
    def __str__(self):
        return f"{self.student} - {self.guarantor}"



class Status(models.Model):

    # Primary key, automatically generated by Django
    id_status = models.AutoField(primary_key=True)

    # Stores the category to which the status belongs
    # Example: Application, Booking, Maintenance, Complaint
    category = models.CharField(max_length=100)

    # Stores the status name
    # Example: Pending, Accepted, Rejected, Completed
    label = models.CharField(max_length=100)

    class Meta:
        db_table = "STATUS"

        # Prevents duplicate status labels within the same category
        constraints = [
            models.UniqueConstraint(
                fields=["category", "label"],
                name="unique_status_per_category"
            )
        ]

    def __str__(self):
        return f"{self.category} - {self.label}"

class IncidentCategory(models.Model):

    # Primary key, automatically generated by Django
    id_incident_cat = models.AutoField(primary_key=True)

    # Stores the incident category name
    # Example: Plumbing, Electricity, Heating, Internet
    label = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = "INCIDENT_CATEGORY"

    def __str__(self):
        return self.label
    
class ComplaintType(models.Model):

    # Primary key, automatically generated by Django
    id_complaint_type = models.AutoField(primary_key=True)

    # Stores the complaint type name
    # Example: Noise, Cleanliness, Security, Staff Behaviour
    label = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = "COMPLAINT_TYPE"

    def __str__(self):
        return self.label
>>>>>>> ec6966a5098b3a896f8de01343d969bba5293b0f
