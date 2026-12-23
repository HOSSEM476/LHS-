from django import forms
from sec1.models import Residence
from .models import AccommodationUnit


class AccommodationSearchForm(forms.Form):

    borough = forms.CharField(required=False, max_length=100,label="Borough",)

    postcode = forms.CharField(required=False,max_length=20,label="Postcode",)

    residence = forms.ModelChoiceField(queryset=Residence.objects.all(),required=False,empty_label="All residences",)

    max_budget = forms.DecimalField(required=False,min_value=0,label="Maximum budget",)

    room_type = forms.ChoiceField(choices=[("", "All room types")] + list(AccommodationUnit.UnitType.choices),required=False,)

    private_bathroom = forms.ChoiceField(choices=[("", "Any"),("yes", "Yes"),("no", "No"),],required=False,)

    facilities = forms.CharField(required=False,label="Facilities",help_text="Example: Wi-Fi, laundry, heating",)

    step_free_access = forms.ChoiceField(choices=[("", "Any"),("yes", "Yes"),("no", "No"),],required=False,label="Step-free access",)

    arrival_date = forms.DateField(required=False,widget=forms.DateInput(attrs={"type": "date"}),)

    length_of_stay = forms.IntegerField(required=False,min_value=1,label="Length of stay (days)",)

class StayCostEstimateForm(forms.Form):
    arrival_date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        label="Arrival date",
    )
    length_of_stay = forms.IntegerField(
        min_value=1,
        label="Length of stay (days)",
    )