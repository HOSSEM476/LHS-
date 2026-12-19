# ---------------------------------------------------------------
# forms.py
# Goal: the form used to create and edit a Residence.
# Rule applied: a ModelForm calls the model's clean() automatically,
# so the rule "manager must have the Residence Manager role" works here.
# ---------------------------------------------------------------

from django import forms
from accounts.models import User
from .models import Residence,University, AcademicPeriod, AccommodationType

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