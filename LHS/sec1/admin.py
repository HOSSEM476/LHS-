<<<<<<< HEAD

from django.contrib import admin
from .models import Residence, Building, Floor, Flat


admin.site.register(Residence)
admin.site.register(Building)
admin.site.register(Floor)
admin.site.register(Flat)

=======
from django.contrib import admin
from .models import (
    AcademicPeriod, University, Residence, Building, Floor, Flat,
    AccommodationType, Room, SharedFacility, Pricing, Student,
    Guarantor, Status, IncidentCategory, ComplaintType,
)


@admin.register(AcademicPeriod)
class AcademicPeriodAdmin(admin.ModelAdmin):
    list_display = ("label", "start_date", "end_date")


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ("name", "website")
    search_fields = ("name",)


@admin.register(Residence)
class ResidenceAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "borough", "postcode", "status", "manager")
    list_filter = ("borough", "status")
    search_fields = ("code", "name", "postcode")


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ("name", "residence")
    list_filter = ("residence",)
    search_fields = ("name",)


@admin.register(Floor)
class FloorAdmin(admin.ModelAdmin):
    list_display = ("floor_number", "building")
    list_filter = ("building__residence",)


@admin.register(Flat)
class FlatAdmin(admin.ModelAdmin):
    list_display = ("flat_number", "floor")
    search_fields = ("flat_number",)


@admin.register(AccommodationType)
class AccommodationTypeAdmin(admin.ModelAdmin):
    list_display = ("label", "capacity", "indicative_area", "private_bathroom")
    list_filter = ("private_bathroom",)


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("room_number", "floor", "accommodation_type", "flat", "status")
    list_filter = ("status", "accommodation_type", "floor__building__residence")
    search_fields = ("room_number",)


@admin.register(SharedFacility)
class SharedFacilityAdmin(admin.ModelAdmin):
    list_display = ("name", "type", "residence")
    list_filter = ("type", "residence")
    search_fields = ("name",)


@admin.register(Pricing)
class PricingAdmin(admin.ModelAdmin):
    list_display = ("residence", "accommodation_type", "rate", "rate_unit",
                    "start_date", "end_date", "bills_included")
    list_filter = ("residence", "accommodation_type", "rate_unit", "bills_included")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "student_number",
                    "university", "period", "arrival_date")
    list_filter = ("university", "period", "study_level")
    search_fields = ("first_name", "last_name", "student_number", "email")


@admin.register(Guarantor)
class GuarantorAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "phone", "email")
    search_fields = ("first_name", "last_name", "email")


@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    list_display = ("category", "label")
    list_filter = ("category",)


@admin.register(IncidentCategory)
class IncidentCategoryAdmin(admin.ModelAdmin):
    list_display = ("label",)


@admin.register(ComplaintType)
class ComplaintTypeAdmin(admin.ModelAdmin):
    list_display = ("label",)
>>>>>>> ec6966a5098b3a896f8de01343d969bba5293b0f
