from django.contrib import admin
from .models import AccommodationStatusHistory, AccommodationUnit , BookingPeriod , UnavailabilityPeriod
from .models import AccommodationRate, IncludedBill , AccommodationPhoto
#An inline allows us to display records belonging to another model directly inside the administration page of a related model.
admin.site.register(BookingPeriod)
admin.site.register(UnavailabilityPeriod)
admin.site.register(AccommodationPhoto)

#Configures the main accommodation administration page.
#Displays unit information and includes the history inline
class StatusHistoryInline(admin.TabularInline):
    model = AccommodationStatusHistory
    extra = 0
    readonly_fields = ("previous_status", "new_status", "changed_by", "reason", "changed_at")
    can_delete = False
class BookingPeriodInline(admin.TabularInline):
    model = BookingPeriod
    extra = 1

class UnavailabilityPeriodInline(admin.TabularInline):
    model = UnavailabilityPeriod
    extra = 1

#Displays the status history inside the accommodation unit's page.
#Table format, read-only, no deletion.
@admin.register(AccommodationUnit)
class AccommodationUnitAdmin(admin.ModelAdmin):
    list_display = ("code", "residence", "unit_type", "current_status", "available_from", "reference_rate")
    list_filter = ("residence", "unit_type", "current_status")
    inlines = [StatusHistoryInline, BookingPeriodInline, UnavailabilityPeriodInline]

    def save_model(self, request, obj, form, change):
        if change and "current_status" in form.changed_data:
            old_status = form.initial.get("current_status")
            new_status = obj.current_status
            super().save_model(request, obj, form, change)
            AccommodationStatusHistory.objects.create(
                unit=obj,
                previous_status=old_status,
                new_status=new_status,
                changed_by=request.user,
                reason="Updated via Django Admin",
            )
        else:
            super().save_model(request, obj, form, change)
            if not change:
                # Optionally record initial status on creation
                AccommodationStatusHistory.objects.create(
                    unit=obj,
                    previous_status=None,
                    new_status=obj.current_status,
                    changed_by=request.user,
                    reason="Initial status on creation",
                )

#Provides a separate administration page for all history records.
#Allows staff to consult history across all units.
@admin.register(AccommodationStatusHistory)
class AccommodationStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ("unit", "previous_status", "new_status", "changed_by", "changed_at")
    list_filter = ("new_status", "changed_at")
    readonly_fields = ("unit", "previous_status", "new_status", "changed_by", "reason", "changed_at")


@admin.register(IncludedBill)
class IncludedBillAdmin(admin.ModelAdmin):
    list_display = ("name",)


@admin.register(AccommodationRate)
class AccommodationRateAdmin(admin.ModelAdmin):
    list_display = ("residence","unit_type","amount","period_unit","start_date","end_date","is_active",)

    list_filter = ("residence","unit_type","period_unit","is_active",)
