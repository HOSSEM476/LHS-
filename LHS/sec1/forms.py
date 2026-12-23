# ---------------------------------------------------------------
# forms.py
# Goal: the form used to create and edit a Residence.
# Rule applied: a ModelForm calls the model's clean() automatically,
# so the rule "manager must have the Residence Manager role" works here.
# ---------------------------------------------------------------

from django import forms
from django.db.models import Q
from accounts.models import User
from .models import Residence,University, AcademicPeriod, AccommodationType
from .models import Building, Floor, Flat, Room, Residence, AccommodationType,SharedFacility, Pricing, Student, Guarantor, Guarantees,Status, IncidentCategory, ComplaintType

# List of allowed statuses.
# Each pair is (value saved in the database, text shown to the user).
# Using a fixed list avoids "Active", "active", "ACTIVE" in the database.
STATUS_CHOICES = [
    ("Active", "Active"),
    ("Inactive", "Inactive"),
    ("Under Maintenance", "Under Maintenance"),
]


class ResidenceForm(forms.ModelForm):
    # We replace the free-text "status" field by a drop-down list
    status = forms.ChoiceField(choices=STATUS_CHOICES)

    class Meta:
        model = Residence           # the form is built from this model
        # Fields shown in the form, in this order
        fields = [
            "code", "name", "address", "borough", "postcode",
            "phone", "email", "status", "manager",
        ]

    def __init__(self, *args, **kwargs):
        # First, let Django build the form normally
        super().__init__(*args, **kwargs)

        # Then we change the "manager" drop-down:
        # show ONLY users who have the Residence Manager role.
        # This prevents a wrong choice before clean() even runs.
        self.fields["manager"].queryset = User.objects.filter(
            role=User.Role.RESIDENCE_MANAGER
        )

######################################################


class UniversityForm(forms.ModelForm):
    class Meta:
        model = University
        fields = ["name", "address", "website"]

######################################################
class AcademicPeriodForm(forms.ModelForm):
    class Meta:
        model = AcademicPeriod
        fields = ["label", "start_date", "end_date"]
        # type="date" shows a calendar in the browser.
        # format="%Y-%m-%d" is needed so the edit page shows the saved date.
        widgets = {
            "start_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "end_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        }
    # The rule "end_date > start_date" is already in the model (CheckConstraint).
    # The form checks it automatically and shows the error.

#######################################################
class AccommodationTypeForm(forms.ModelForm):
    class Meta:
        model = AccommodationType
        fields = [
            "label", "capacity", "indicative_area",
            "private_bathroom", "included_services",
        ]

    # Business rule: capacity must be at least 1.
    # PositiveIntegerField accepts 0, so we check it here.
    # A method named clean_<field> checks one field.
    def clean_capacity(self):
        capacity = self.cleaned_data["capacity"]
        if capacity < 1:
            raise forms.ValidationError("Capacity must be at least 1.")
        return capacity

    # Business rule: the area must be greater than 0.
    def clean_indicative_area(self):
        area = self.cleaned_data["indicative_area"]
        if area <= 0:
            raise forms.ValidationError("Area must be greater than 0.")
        return area


# ---------------------------------------------------------------
# LABEL FUNCTIONS
# Problem: "Building A" exists in many residences, so a drop-down
# with only "Building A" is not clear.
# Solution: show the full path. Views use these functions too.
# ---------------------------------------------------------------
def building_label(b):
    return f"{b.residence.name} / {b.name}"

def floor_label(f):
    return f"{f.building.residence.name} / {f.building.name} / Floor {f.floor_number}"

def flat_label(fl):
    return (f"{fl.floor.building.residence.name} / {fl.floor.building.name} "
            f"/ Floor {fl.floor.floor_number} / Flat {fl.flat_number}")


# Room statuses written in the project text (Section 2).
# NOTE: agree these exact words with the teammate who does Section 2.
ROOM_STATUS_CHOICES = [
    ("Available", "Available"),
    ("Temporarily reserved", "Temporarily reserved"),
    ("Occupied", "Occupied"),
    ("Being prepared", "Being prepared"),
    ("Under maintenance", "Under maintenance"),
    ("Unavailable", "Unavailable"),
]


class BuildingForm(forms.ModelForm):
    class Meta:
        model = Building
        fields = ["residence", "name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Residences sorted by name in the drop-down
        self.fields["residence"].queryset = Residence.objects.order_by("name")


class FloorForm(forms.ModelForm):
    class Meta:
        model = Floor
        fields = ["building", "floor_number"]
    # Rule "unique_floor_per_building" is in the model.
    # The form checks it automatically (both fields are in the form).

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # select_related loads the residence in the same SQL query
        self.fields["building"].queryset = (
            Building.objects.select_related("residence")
            .order_by("residence__name", "name")
        )
        # Show "Residence / Building" instead of only the building name
        self.fields["building"].label_from_instance = building_label


class FlatForm(forms.ModelForm):
    class Meta:
        model = Flat
        fields = ["floor", "flat_number"]
    # Rule "unique_flat_per_floor" is checked automatically.

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["floor"].queryset = (
            Floor.objects.select_related("building__residence")
            .order_by("building__residence__name", "building__name", "floor_number")
        )
        self.fields["floor"].label_from_instance = floor_label


class RoomForm(forms.ModelForm):
    # Drop-down list instead of free text (avoids "available", "Avail"...)
    status = forms.ChoiceField(choices=ROOM_STATUS_CHOICES)

    class Meta:
        model = Room
        fields = [
            "room_number", "floor_area", "furniture", "accessibility",
            "status", "floor", "accommodation_type", "flat",
        ]
    # Rule "the flat must be on the same floor as the room" is Room.clean().
    # It runs here because "floor" and "flat" are both in the form.

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["floor"].queryset = (
            Floor.objects.select_related("building__residence")
            .order_by("building__residence__name", "building__name", "floor_number")
        )
        self.fields["floor"].label_from_instance = floor_label

        self.fields["accommodation_type"].queryset = AccommodationType.objects.order_by("label")

        self.fields["flat"].queryset = (
            Flat.objects.select_related("floor__building__residence")
            .order_by("floor__building__residence__name", "floor__building__name",
                      "floor__floor_number", "flat_number")
        )
        self.fields["flat"].label_from_instance = flat_label

        # ---------------------------------------------------------------
# Fixed lists (drop-downs). They avoid "Laundry", "laundry", "LAUNDRY".
# NOTE: agree these words with your teammates (they will use them too).
# ---------------------------------------------------------------
FACILITY_TYPE_CHOICES = [
    ("Study room", "Study room"), ("Laundry room", "Laundry room"),
    ("Lounge", "Lounge"), ("Reception", "Reception"),
    ("Bicycle storage", "Bicycle storage"), ("Gym", "Gym"),
    ("Internet area", "Internet area"),
]
RELATIONSHIP_CHOICES = [
    ("Father", "Father"), ("Mother", "Mother"),
    ("Guardian", "Guardian"), ("Other", "Other"),
]
VERIFICATION_CHOICES = [
    ("Pending", "Pending"), ("Information requested", "Information requested"),
    ("Verified", "Verified"), ("Rejected", "Rejected"),
]
STATUS_CATEGORY_CHOICES = [
    ("Application", "Application"), ("Booking", "Booking"),
    ("Agreement", "Agreement"), ("Payment", "Payment"),
    ("Maintenance", "Maintenance"), ("Complaint", "Complaint"),
]


# ---------------- SHARED FACILITY ----------------
class SharedFacilityForm(forms.ModelForm):
    type = forms.ChoiceField(choices=FACILITY_TYPE_CHOICES)

    class Meta:
        model = SharedFacility
        fields = ["residence", "name", "type"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["residence"].queryset = Residence.objects.order_by("name")


# ---------------- PRICING ----------------
class PricingForm(forms.ModelForm):
    class Meta:
        model = Pricing
        fields = [
            "residence", "accommodation_type", "rate", "rate_unit",
            "start_date", "end_date", "bills_included", "discount", "conditions",
        ]
        # type="date" shows a calendar; format is needed to show saved dates in edit
        widgets = {
            "start_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "end_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["residence"].queryset = Residence.objects.order_by("name")
        self.fields["accommodation_type"].queryset = AccommodationType.objects.order_by("label")

    # BUSINESS RULE (Section 2): one rate for a residence + type + period.
    # Two periods overlap if: start1 <= end2 AND end1 >= start2.
    def clean(self):
        cleaned = super().clean()
        residence = cleaned.get("residence")
        acc_type = cleaned.get("accommodation_type")
        start = cleaned.get("start_date")
        end = cleaned.get("end_date")

        if residence and acc_type and start and end:
            overlapping = Pricing.objects.filter(
                residence=residence, accommodation_type=acc_type,
                start_date__lte=end, end_date__gte=start,
            )
            # When we edit, we must not compare the record with itself
            if self.instance.pk:
                overlapping = overlapping.exclude(pk=self.instance.pk)
            if overlapping.exists():
                raise forms.ValidationError(
                    "A price already exists for this residence and type "
                    "in an overlapping period."
                )
        return cleaned


# ---------------- STUDENT ----------------
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "first_name", "last_name", "email", "phone", "address",
            "student_number", "course", "study_level",
            "course_start_date", "arrival_date",
            "emergency_contact_name", "emergency_contact_phone",
            "university", "period", "user",
        ]
        widgets = {
            "course_start_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "arrival_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["university"].queryset = University.objects.order_by("name")
        self.fields["period"].queryset = AcademicPeriod.objects.order_by("-start_date")

        # The user list: ONLY accounts with the Student role
        # that do not have a student profile yet (OneToOne rule).
        users = User.objects.filter(role=User.Role.STUDENT)
        if self.instance.user_id:
            # editing: keep the current user in the list
            users = users.filter(Q(student_profile__isnull=True) | Q(pk=self.instance.user_id))
        else:
            users = users.filter(student_profile__isnull=True)
        self.fields["user"].queryset = users.order_by("username")
        self.fields["user"].label_from_instance = lambda u: f"{u.username} ({u.email})"


# ---------------- GUARANTOR ----------------
class GuarantorForm(forms.ModelForm):
    class Meta:
        model = Guarantor
        fields = ["first_name", "last_name", "address", "phone", "email"]


# ---------------- GUARANTEES (link student - guarantor) ----------------
class GuaranteesForm(forms.ModelForm):
    relationship = forms.ChoiceField(choices=RELATIONSHIP_CHOICES)
    verification_status = forms.ChoiceField(choices=VERIFICATION_CHOICES)

    class Meta:
        model = Guarantees
        fields = ["student", "guarantor", "relationship", "verification_status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["student"].queryset = Student.objects.order_by("last_name", "first_name")
        self.fields["student"].label_from_instance = lambda s: f"{s.student_number} - {s}"
        self.fields["guarantor"].queryset = Guarantor.objects.order_by("last_name", "first_name")

        # _state.adding is True for a NEW record, False for an existing one.
        # (We do not use instance.pk: for a composite key it is never empty.)
        # When we edit, student and guarantor are LOCKED, because they are the key.
        # To change them: delete the link and create a new one.
        if not self.instance._state.adding:
            self.fields["student"].disabled = True
            self.fields["guarantor"].disabled = True

    # RULE: the same pair (student, guarantor) cannot exist twice
    def clean(self):
        cleaned = super().clean()
        if self.instance._state.adding:
            student = cleaned.get("student")
            guarantor = cleaned.get("guarantor")
            if student and guarantor and Guarantees.objects.filter(
                student=student, guarantor=guarantor
            ).exists():
                raise forms.ValidationError("This guarantor is already linked to this student.")
        return cleaned


# ---------------- STATUS / INCIDENT CATEGORY / COMPLAINT TYPE ----------------
class StatusForm(forms.ModelForm):
    category = forms.ChoiceField(choices=STATUS_CATEGORY_CHOICES)

    class Meta:
        model = Status
        fields = ["category", "label"]
    # The rule "unique category + label" is in the model: the form shows the error.


class IncidentCategoryForm(forms.ModelForm):
    class Meta:
        model = IncidentCategory
        fields = ["label"]


class ComplaintTypeForm(forms.ModelForm):
    class Meta:
        model = ComplaintType
        fields = ["label"]