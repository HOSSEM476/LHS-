from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from sec1.models import AccommodationType, Guarantor, Residence, Room, Status, Student


class Application(models.Model):
    class SourceChannel(models.TextChoices):
        ONLINE = "online", "Online"
        RECEPTION = "reception", "Reception"
        EMAIL = "email", "Email"

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="applications",
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="submitted_applications",
    )
    source_channel = models.CharField(
        max_length=20,
        choices=SourceChannel.choices,
        default=SourceChannel.ONLINE,
    )
    preferred_residence = models.ForeignKey(
        Residence,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="preferred_applications",
    )
    preferred_borough = models.CharField(max_length=100, blank=True)
    accommodation_type = models.ForeignKey(
        AccommodationType,
        on_delete=models.PROTECT,
        related_name="applications",
    )
    arrival_date = models.DateField()
    requested_period = models.CharField(max_length=100)
    indicative_budget = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    preferences_notes = models.TextField(blank=True)

    status = models.ForeignKey(
        Status,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="applications",
    )
    officer_comments = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    decision_date = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_applications",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        label = (getattr(self.status, "label", "") or "").strip().lower()
        if label == "rejected" and not (self.rejection_reason or "").strip():
            raise ValidationError({"rejection_reason": "سبب الرفض مطلوب عند رفض الطلب."})

    def save(self, *args, **kwargs):
        label = (getattr(self.status, "label", "") or "").strip().lower()
        if label in {"accepted", "rejected"} and self.decision_date is None:
            self.decision_date = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        status_label = self.status.label if self.status else "No status"
        return f"Application #{self.pk} - {self.student} ({status_label})"


class ApplicationChoice(models.Model):
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="choices",
    )
    rank = models.PositiveSmallIntegerField()
    residence = models.ForeignKey(
        Residence,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="application_choices",
    )
    accommodation_type = models.ForeignKey(
        AccommodationType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="application_choices",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="application_choices",
    )
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["rank"]
        constraints = [
            models.UniqueConstraint(
                fields=["application", "rank"],
                name="unique_rank_per_application",
            )
        ]

    def __str__(self):
        return f"Choice #{self.rank} (App #{self.application_id})"


class StudentDocument(models.Model):
    class DocType(models.TextChoices):
        ENROLMENT_PROOF = "enrolment", "Proof of Enrolment"
        ADMISSION_LETTER = "admission", "Admission Letter"
        ID_PASSPORT = "id_passport", "ID / Passport"
        GUARANTOR_DOC = "guarantor", "Guarantor Document"
        OTHER = "other", "Other"

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="documents",
    )
    guarantor = models.ForeignKey(
        Guarantor,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="documents",
    )
    doc_type = models.CharField(max_length=20, choices=DocType.choices)
    file = models.FileField(upload_to="student_docs/%Y/%m/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_doc_type_display()} - {self.student}"


class ApplicationStatusLog(models.Model):
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="status_logs",
    )
    old_status = models.ForeignKey(
        Status,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="old_status_logs",
    )
    new_status = models.ForeignKey(
        Status,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="new_status_logs",
    )
    comment = models.TextField(blank=True)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="application_status_logs",
    )
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]

    def __str__(self):
        return f"Log App #{self.application_id} -> {self.new_status}"