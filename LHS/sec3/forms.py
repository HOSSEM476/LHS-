from django import forms
from django.forms import inlineformset_factory
from sec1.models import Guarantor, Guarantees, Student
from .models import Application, ApplicationChoice, StudentDocument


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
            "address",
            "university",
            "student_number",
            "course",
            "study_level",
            "period",
            "course_start_date",
            "arrival_date",
            "emergency_contact_name",
            "emergency_contact_phone",
        ]
        widgets = {
            "course_start_date": forms.DateInput(attrs={"type": "date"}),
            "arrival_date": forms.DateInput(attrs={"type": "date"}),
        }


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = [
            "source_channel",
            "preferred_residence",
            "preferred_borough",
            "accommodation_type",
            "arrival_date",
            "requested_period",
            "indicative_budget",
            "preferences_notes",
        ]
        widgets = {
            "arrival_date": forms.DateInput(attrs={"type": "date"}),
            "preferences_notes": forms.Textarea(attrs={"rows": 3}),
        }


ApplicationChoiceFormSet = inlineformset_factory(
    Application,
    ApplicationChoice,
    fields=["rank", "residence", "accommodation_type", "room", "notes"],
    extra=2,
    can_delete=True,
)


class ApplicationReviewForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["status", "officer_comments", "rejection_reason"]
        widgets = {
            "officer_comments": forms.Textarea(attrs={"rows": 3}),
            "rejection_reason": forms.Textarea(attrs={"rows": 2}),
        }

    def clean(self):
        cleaned = super().clean()
        status = cleaned.get("status")
        reason = (cleaned.get("rejection_reason") or "").strip()
        if status and getattr(status, "label", str(status)).lower() == "rejected" and not reason:
            self.add_error("rejection_reason", "سبب الرفض مطلوب عند رفض الطلب.")
        return cleaned


class GuarantorForm(forms.ModelForm):
    class Meta:
        model = Guarantor
        fields = ["first_name", "last_name", "address", "phone", "email"]


class GuaranteesLinkForm(forms.ModelForm):
    class Meta:
        model = Guarantees
        fields = ["guarantor", "relationship"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "guarantor" in self.fields:
            self.fields["guarantor"].required = False


class GuarantorReviewForm(forms.ModelForm):
    class Meta:
        model = Guarantees
        fields = ["verification_status"]


class StudentDocumentForm(forms.ModelForm):
    class Meta:
        model = StudentDocument
        fields = ["doc_type", "application", "guarantor", "file"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "guarantor" in self.fields:
            self.fields["guarantor"].required = False