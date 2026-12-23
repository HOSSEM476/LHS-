from django.contrib import admin
from .models import Application, ApplicationChoice, ApplicationStatusLog, StudentDocument


class ApplicationChoiceInline(admin.TabularInline):
    model = ApplicationChoice
    extra = 1


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "student",
        "status",
        "source_channel",
        "arrival_date",
        "requested_period",
        "decision_date",
        "created_at",
    )
    list_filter = ("status", "source_channel", "accommodation_type")
    search_fields = ("student__first_name", "student__last_name", "preferred_borough")
    inlines = [ApplicationChoiceInline]


@admin.register(StudentDocument)
class StudentDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "doc_type", "application", "guarantor", "uploaded_at")
    list_filter = ("doc_type",)
    search_fields = ("student__first_name", "student__last_name", "file")


@admin.register(ApplicationStatusLog)
class ApplicationStatusLogAdmin(admin.ModelAdmin):
    list_display = ("id", "application", "old_status", "new_status", "changed_by", "changed_at")
    list_filter = ("new_status",)
    readonly_fields = ("changed_at",)