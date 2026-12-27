# ===============================================================
#
# Goal: CRUD (Create, Read, Update, Delete) + search + filters
#       + print list for the Section 1 reference tables.
#
# Summary of the changes compared with the first version:
#   CHANGE 1: Residence now uses the base classes (less code).
#   CHANGE 2: ReferenceMixin has the option "has_detail" (NEW).
#   CHANGE 3: BaseListView has the options "filters" and
#             "select_related" and sends "query_string" (NEW).
#   CHANGE 4: BaseDeleteView has the option "delete_hint" (NEW).
#   CHANGE 5: University, AcademicPeriod and AccommodationType
#             are added.
# ===============================================================

from django.contrib import messages
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)

from .forms import (
    ResidenceForm, UniversityForm, AcademicPeriodForm, AccommodationTypeForm,
    BuildingForm, FloorForm, FlatForm, RoomForm, building_label,
    # NEW:
    SharedFacilityForm, PricingForm, StudentForm, GuarantorForm,
    GuaranteesForm, StatusForm, IncidentCategoryForm, ComplaintTypeForm,
)
from .mixins import StaffRequiredMixin
from .models import (
    Residence, University, AcademicPeriod, AccommodationType,
    Building, Floor, Flat, Room,
    # NEW:
    SharedFacility, Pricing, Student, Guarantor, Guarantees,
    Status, IncidentCategory, ComplaintType,
)


# ===============================================================
# PART 1: BASE CLASSES
# Written once. Every entity reuses them (inheritance).
# ===============================================================

class ReferenceMixin(StaffRequiredMixin):
    """Sends the title and the URL names to the template.
    Rule applied: only staff can use it (StaffRequiredMixin)."""

    title = ""         # page title, example: "Universities"
    item_name = ""     # name of one record, example: "University"
    url_prefix = ""    # start of the URL names, example: "university"

    # NEW (CHANGE 2): True if the entity has a detail page.
    # False by default, so University & co. have no "View" link.
    has_detail = False

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # URL names look like "sec1:university_list".
        # The templates use them with {% url list_url %}.
        p = f"sec1:{self.url_prefix}"
        ctx["title"] = self.title
        ctx["item_name"] = self.item_name
        ctx["list_url"] = f"{p}_list"
        ctx["print_url"] = f"{p}_print"
        ctx["create_url"] = f"{p}_create"
        ctx["update_url"] = f"{p}_update"
        ctx["delete_url"] = f"{p}_delete"

        # NEW (CHANGE 2): empty text = no "View" link in the table
        ctx["detail_url"] = f"{p}_detail" if self.has_detail else ""
        return ctx


class BaseListView(ReferenceMixin, ListView):
    """List + search + filters + pages.
    Each entity gives its own columns, search fields and filters."""

    template_name = "sec1/generic_list.html"
    paginate_by = 10

    columns = []          # list of (column title, attribute path)
    search_fields = []    # model fields used by the search box
    filters = []          # (field, label): drop-down with the values found in the table
    select_related = []   # foreign keys to load in the same SQL query
    fk_filters = []       # (lookup, label, options_function): filter by foreign key

    # NEW: arguments used to build the links of ONE row.
    # Normal tables: the id. Guarantees overrides this (2 ids).
    def get_url_args(self, obj):
        return [obj.pk]

    def get_queryset(self):
        qs = super().get_queryset()

        if self.select_related:
            qs = qs.select_related(*self.select_related)

        # SEARCH BOX: field1 contains q OR field2 contains q ...
        q = self.request.GET.get("q", "").strip()
        if q:
            condition = Q()
            for field in self.search_fields:
                condition |= Q(**{f"{field}__icontains": q})
            qs = qs.filter(condition)

        # SIMPLE FILTERS: each chosen value adds an AND condition
        for field, _label in self.filters:
            value = self.request.GET.get(field, "")
            if value:
                qs = qs.filter(**{field: value})

        # FOREIGN KEY FILTERS: the drop-down sends the ID of the record.
        # isdigit() protects us if someone writes text in the URL.
        for lookup, _label, _options in self.fk_filters:
            value = self.request.GET.get(lookup, "")
            if value.isdigit():
                qs = qs.filter(**{lookup: int(value)})
        return qs

    @staticmethod
    def get_cell(obj, attr):
        # "attr" can be a dotted path, example "floor.building.name"
        value = obj
        for part in attr.split("."):
            value = getattr(value, part, None)
            if value is None:
                break

        # NEW: if the value is a method (example get_rate_unit_display),
        # we call it to get the readable text.
        if callable(value):
            value = value()

        if value is None or value == "":
            return "-"
        if isinstance(value, bool):          # True/False becomes Yes/No
            return "Yes" if value else "No"
        return value

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["headers"] = [header for header, _ in self.columns]

        # CHANGE: each row now carries its own links (built here, not in the template)
        p = f"sec1:{self.url_prefix}"
        rows = []
        for obj in ctx["object_list"]:
            args = self.get_url_args(obj)
            rows.append({
                "cells": [self.get_cell(obj, attr) for _, attr in self.columns],
                # empty text = no "View" link for this entity
                "detail_link": reverse(f"{p}_detail", args=args) if self.has_detail else "",
                "update_link": reverse(f"{p}_update", args=args),
                "delete_link": reverse(f"{p}_delete", args=args),
            })
        ctx["rows"] = rows

        ctx["q"] = self.request.GET.get("q", "")

        # Filter drop-downs: each option = {"value", "text", "selected"}
        boxes = []
        for field, label in self.filters:
            selected = self.request.GET.get(field, "")
            values = (self.model.objects.values_list(field, flat=True)
                      .distinct().order_by(field))
            boxes.append({
                "name": field, "label": label,
                "options": [{"value": v, "text": v, "selected": str(v) == selected}
                            for v in values],
            })
        for lookup, label, get_options in self.fk_filters:
            selected = self.request.GET.get(lookup, "")
            boxes.append({
                "name": lookup, "label": label,
                "options": [{"value": pk, "text": text, "selected": str(pk) == selected}
                            for pk, text in get_options()],
            })
        ctx["filter_boxes"] = boxes

        # Search + filters as URL text, without the page number
        params = self.request.GET.copy()
        params.pop("page", None)
        ctx["query_string"] = params.urlencode()
        return ctx
    
class BaseCreateView(ReferenceMixin, CreateView):
    """Form to add a new record."""
    template_name = "sec1/generic_form.html"

    def get_success_url(self):
        # After saving, go back to the list of this entity
        return reverse(f"sec1:{self.url_prefix}_list")

    def form_valid(self, form):
        # Runs only when the form has NO errors
        # (this includes the checks of the model clean()).
        messages.success(self.request, f"{self.item_name} created.")
        return super().form_valid(form)      # saves the object and redirects


class BaseUpdateView(ReferenceMixin, UpdateView):
    """Same form, but with the existing data."""
    template_name = "sec1/generic_form.html"     # same template as create

    def get_success_url(self):
        return reverse(f"sec1:{self.url_prefix}_list")

    def form_valid(self, form):
        messages.success(self.request, f"{self.item_name} updated.")
        return super().form_valid(form)


class BaseDeleteView(ReferenceMixin, DeleteView):
    """Ask confirmation, then delete."""
    template_name = "sec1/generic_confirm_delete.html"

    # NEW (CHANGE 4): optional advice added to the error message.
    # Example for Residence: "Deactivate it instead."
    delete_hint = ""

    def get_success_url(self):
        return reverse(f"sec1:{self.url_prefix}_list")

    def form_valid(self, form):
        try:
            # This line really deletes the record
            response = super().form_valid(form)
        except ProtectedError:
            # Our models use on_delete=PROTECT.
            # If other records use this one, Django refuses to delete it.
            messages.error(
                self.request,
                f"Cannot delete: this {self.item_name.lower()} is used by other records. "
                f"{self.delete_hint}",             # NEW (CHANGE 4)
            )
            # CHANGE 1: we go back to the LIST now.
            # Before, Residence went back to its detail page.
            return redirect(self.get_success_url())

        messages.success(self.request, f"{self.item_name} deleted.")
        return response


# ===============================================================
# PART 2: RESIDENCE
# ===============================================================

class ResidenceConfig:
    """Settings of this entity. It goes FIRST in the class list,
    so its values replace the empty values of the base classes."""

    model = Residence
    title = "Residences"
    item_name = "Residence"
    url_prefix = "residence"        # gives residence_list, residence_print...
    ordering = ["code"]             # sort by code

    select_related = ["manager"]    # NEW: load the manager with the residence
    has_detail = True               # NEW: show the "View" link
    delete_hint = "Deactivate it instead."   # NEW: advice in the error message

    # Columns of the table on screen
    columns = [
        ("Code", "code"), ("Name", "name"), ("Borough", "borough"),
        ("Postcode", "postcode"), ("Status", "status"), ("Manager", "manager"),
    ]
    # More columns for the printed list (same 8 columns as before)
    print_columns = columns + [("Address", "address"), ("Phone", "phone")]

    search_fields = ["code", "name", "postcode"]
    filters = [("borough", "Borough"), ("status", "Status")]   # NEW


class ResidenceListView(ResidenceConfig, BaseListView):
    pass


class ResidencePrintView(ResidenceConfig, BaseListView):
    template_name = "sec1/generic_print.html"   # clean page without menu
    paginate_by = None                          # None = all rows, no pages
    columns = ResidenceConfig.print_columns     # the print page uses the long list


class ResidenceCreateView(ResidenceConfig, BaseCreateView):
    form_class = ResidenceForm


class ResidenceUpdateView(ResidenceConfig, BaseUpdateView):
    form_class = ResidenceForm


class ResidenceDeleteView(ResidenceConfig, BaseDeleteView):
    pass


# ---------------------------------------------------------------
# These 2 views are specific to Residence, so they stay as they were.
# ---------------------------------------------------------------
class ResidenceDetailView(StaffRequiredMixin, DetailView):
    """All the information of one residence."""
    model = Residence
    template_name = "sec1/residence_detail.html"
    context_object_name = "residence"       # the template uses {{ residence }}


class ResidenceDeactivateView(StaffRequiredMixin, View):
    """Safe alternative to delete: the status becomes Inactive.
    The project says "delete OR deactivate", so we offer both."""

    # Only POST is defined, so opening this URL in the browser (GET)
    # does nothing. The button in the detail page sends a POST.
    def post(self, request, pk):
        # get_object_or_404: returns the residence, or shows a 404 page
        residence = get_object_or_404(Residence, pk=pk)

        residence.status = "Inactive"    # we keep the record, we only change its status
        residence.save()

        messages.success(request, "Residence deactivated.")
        return redirect("sec1:residence_list")


# ===============================================================
# PART 3: UNIVERSITY   (CHANGE 5: new entity)
# ===============================================================

class UniversityConfig:
    model = University
    title = "Universities"
    item_name = "University"
    url_prefix = "university"
    ordering = ["name"]
    columns = [("Name", "name"), ("Address", "address"), ("Website", "website")]
    search_fields = ["name", "address"]


class UniversityListView(UniversityConfig, BaseListView):
    pass


class UniversityPrintView(UniversityConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None


class UniversityCreateView(UniversityConfig, BaseCreateView):
    form_class = UniversityForm


class UniversityUpdateView(UniversityConfig, BaseUpdateView):
    form_class = UniversityForm


class UniversityDeleteView(UniversityConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 4: ACADEMIC PERIOD   (CHANGE 5: new entity)
# ===============================================================

class AcademicPeriodConfig:
    model = AcademicPeriod
    title = "Academic periods"
    item_name = "Academic period"
    url_prefix = "period"             # gives period_list, period_print...
    ordering = ["-start_date"]        # "-" = newest first
    columns = [("Label", "label"), ("Start date", "start_date"), ("End date", "end_date")]
    search_fields = ["label"]


class AcademicPeriodListView(AcademicPeriodConfig, BaseListView):
    pass


class AcademicPeriodPrintView(AcademicPeriodConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None


class AcademicPeriodCreateView(AcademicPeriodConfig, BaseCreateView):
    form_class = AcademicPeriodForm


class AcademicPeriodUpdateView(AcademicPeriodConfig, BaseUpdateView):
    form_class = AcademicPeriodForm


class AcademicPeriodDeleteView(AcademicPeriodConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 5: ACCOMMODATION TYPE   (CHANGE 5: new entity)
# ===============================================================

class AccommodationTypeConfig:
    model = AccommodationType
    title = "Accommodation types"
    item_name = "Accommodation type"
    url_prefix = "accommodation_type"
    ordering = ["label"]
    columns = [
        ("Type", "label"),
        ("Capacity", "capacity"),
        ("Area (m²)", "indicative_area"),
        ("Private bathroom", "private_bathroom"),   # True/False shown as Yes/No
        ("Included services", "included_services"),
    ]
    search_fields = ["label", "included_services"]


class AccommodationTypeListView(AccommodationTypeConfig, BaseListView):
    pass


class AccommodationTypePrintView(AccommodationTypeConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None


class AccommodationTypeCreateView(AccommodationTypeConfig, BaseCreateView):
    form_class = AccommodationTypeForm


class AccommodationTypeUpdateView(AccommodationTypeConfig, BaseUpdateView):
    form_class = AccommodationTypeForm


class AccommodationTypeDeleteView(AccommodationTypeConfig, BaseDeleteView):
    pass

# ===============================================================
# OPTION FUNCTIONS for the foreign key filters (NEW)
# Each function returns a list of (id, text).
# They are called when the page opens, so the list is always up to date.
# ===============================================================
def residence_options():
    return [(r.pk, r.name) for r in Residence.objects.order_by("name")]


def building_options():
    # select_related: loads the residence in the same query
    qs = Building.objects.select_related("residence").order_by("residence__name", "name")
    return [(b.pk, building_label(b)) for b in qs]


def type_options():
    return [(t.pk, t.label) for t in AccommodationType.objects.order_by("label")]


# ===============================================================
# PART 6: BUILDING
# ===============================================================
class BuildingConfig:
    model = Building
    title = "Buildings"
    item_name = "Building"
    url_prefix = "building"
    ordering = ["residence__name", "name"]
    select_related = ["residence"]
    columns = [("Residence", "residence.name"), ("Building", "name")]
    search_fields = ["name", "residence__name"]
    fk_filters = [("residence", "Residence", residence_options)]


class BuildingListView(BuildingConfig, BaseListView):
    pass

class BuildingPrintView(BuildingConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class BuildingCreateView(BuildingConfig, BaseCreateView):
    form_class = BuildingForm

class BuildingUpdateView(BuildingConfig, BaseUpdateView):
    form_class = BuildingForm

class BuildingDeleteView(BuildingConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 7: FLOOR
# ===============================================================
class FloorConfig:
    model = Floor
    title = "Floors"
    item_name = "Floor"
    url_prefix = "floor"
    ordering = ["building__residence__name", "building__name", "floor_number"]
    # "__" in select_related follows several foreign keys in ONE query
    select_related = ["building__residence"]
    columns = [
        ("Residence", "building.residence.name"),   # dotted path: floor -> building -> residence
        ("Building", "building.name"),
        ("Floor number", "floor_number"),
    ]
    search_fields = ["building__name", "building__residence__name"]
    fk_filters = [
        ("building__residence", "Residence", residence_options),
        ("building", "Building", building_options),
    ]


class FloorListView(FloorConfig, BaseListView):
    pass

class FloorPrintView(FloorConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class FloorCreateView(FloorConfig, BaseCreateView):
    form_class = FloorForm

class FloorUpdateView(FloorConfig, BaseUpdateView):
    form_class = FloorForm

class FloorDeleteView(FloorConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 8: FLAT
# ===============================================================
class FlatConfig:
    model = Flat
    title = "Flats"
    item_name = "Flat"
    url_prefix = "flat"
    ordering = ["floor__building__residence__name", "floor__building__name",
                "floor__floor_number", "flat_number"]
    select_related = ["floor__building__residence"]
    columns = [
        ("Residence", "floor.building.residence.name"),
        ("Building", "floor.building.name"),
        ("Floor", "floor.floor_number"),
        ("Flat", "flat_number"),
    ]
    search_fields = ["flat_number", "floor__building__name",
                     "floor__building__residence__name"]
    fk_filters = [
        ("floor__building__residence", "Residence", residence_options),
        ("floor__building", "Building", building_options),
    ]


class FlatListView(FlatConfig, BaseListView):
    pass

class FlatPrintView(FlatConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class FlatCreateView(FlatConfig, BaseCreateView):
    form_class = FlatForm

class FlatUpdateView(FlatConfig, BaseUpdateView):
    form_class = FlatForm

class FlatDeleteView(FlatConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 9: ROOM
# ===============================================================
class RoomConfig:
    model = Room
    title = "Rooms"
    item_name = "Room"
    url_prefix = "room"
    ordering = ["floor__building__residence__name", "floor__building__name",
                "floor__floor_number", "room_number"]
    # flat can be NULL: select_related uses a LEFT JOIN, so it still works
    select_related = ["floor__building__residence", "accommodation_type", "flat"]
    delete_hint = "Change its status instead."
    columns = [
        ("Residence", "floor.building.residence.name"),
        ("Building", "floor.building.name"),
        ("Floor", "floor.floor_number"),
        ("Flat", "flat.flat_number"),            # shows "-" when the room has no flat
        ("Room", "room_number"),
        ("Type", "accommodation_type.label"),
        ("Area (m²)", "floor_area"),
        ("Status", "status"),
    ]
    search_fields = ["room_number", "flat__flat_number", "floor__building__name",
                     "floor__building__residence__name"]
    filters = [("status", "Status")]              # simple filter (values in the table)
    fk_filters = [
        ("floor__building__residence", "Residence", residence_options),
        ("floor__building", "Building", building_options),
        ("accommodation_type", "Type", type_options),
    ]


class RoomListView(RoomConfig, BaseListView):
    pass

class RoomPrintView(RoomConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class RoomCreateView(RoomConfig, BaseCreateView):
    form_class = RoomForm

class RoomUpdateView(RoomConfig, BaseUpdateView):
    form_class = RoomForm

class RoomDeleteView(RoomConfig, BaseDeleteView):
    pass

# ===============================================================
# NEW OPTION FUNCTIONS for foreign key filters
# (type_options and residence_options already exist above)
# ===============================================================
def university_options():
    return [(u.pk, u.name) for u in University.objects.order_by("name")]


def period_options():
    return [(p.pk, p.label) for p in AcademicPeriod.objects.order_by("-start_date")]


# ===============================================================
# PART 10: SHARED FACILITY
# ===============================================================
class SharedFacilityConfig:
    model = SharedFacility
    title = "Shared facilities"
    item_name = "Shared facility"
    url_prefix = "facility"
    ordering = ["residence__name", "name"]
    select_related = ["residence"]
    columns = [("Residence", "residence.name"), ("Facility", "name"), ("Type", "type")]
    search_fields = ["name", "type", "residence__name"]
    filters = [("type", "Type")]
    fk_filters = [("residence", "Residence", residence_options)]


class SharedFacilityListView(SharedFacilityConfig, BaseListView):
    pass

class SharedFacilityPrintView(SharedFacilityConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class SharedFacilityCreateView(SharedFacilityConfig, BaseCreateView):
    form_class = SharedFacilityForm

class SharedFacilityUpdateView(SharedFacilityConfig, BaseUpdateView):
    form_class = SharedFacilityForm

class SharedFacilityDeleteView(SharedFacilityConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 11: PRICING
# ===============================================================
class PricingConfig:
    model = Pricing
    title = "Pricing"
    item_name = "Price"
    url_prefix = "pricing"
    ordering = ["residence__name", "accommodation_type__label", "-start_date"]
    select_related = ["residence", "accommodation_type"]
    columns = [
        ("Residence", "residence.name"),
        ("Type", "accommodation_type.label"),
        ("Rate", "rate"),
        ("Unit", "get_rate_unit_display"),     # method: shows "Weekly" or "Monthly"
        ("Start", "start_date"),
        ("End", "end_date"),
        ("Bills included", "bills_included"),
        ("Discount (%)", "discount"),
    ]
    # The printed list also shows the discount conditions
    print_columns = columns + [("Conditions", "conditions")]
    search_fields = ["residence__name", "accommodation_type__label"]
    filters = [("rate_unit", "Rate unit")]
    fk_filters = [
        ("residence", "Residence", residence_options),
        ("accommodation_type", "Type", type_options),
    ]


class PricingListView(PricingConfig, BaseListView):
    pass

class PricingPrintView(PricingConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None
    columns = PricingConfig.print_columns

class PricingCreateView(PricingConfig, BaseCreateView):
    form_class = PricingForm

class PricingUpdateView(PricingConfig, BaseUpdateView):
    form_class = PricingForm

class PricingDeleteView(PricingConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 12: STUDENT
# ===============================================================
class StudentConfig:
    model = Student
    title = "Students"
    item_name = "Student"
    url_prefix = "student"
    ordering = ["last_name", "first_name"]
    select_related = ["university", "period"]
    has_detail = True                       # "View" link -> student_detail
    columns = [
        ("Student no.", "student_number"), ("First name", "first_name"),
        ("Last name", "last_name"), ("Email", "email"),
        ("University", "university.name"), ("Period", "period.label"),
        ("Arrival", "arrival_date"),
    ]
    print_columns = columns + [("Phone", "phone"), ("Course", "course"), ("Level", "study_level")]
    search_fields = ["first_name", "last_name", "student_number", "email"]
    filters = [("study_level", "Study level")]
    fk_filters = [
        ("university", "University", university_options),
        ("period", "Academic period", period_options),
    ]


class StudentListView(StudentConfig, BaseListView):
    pass

class StudentPrintView(StudentConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None
    columns = StudentConfig.print_columns

class StudentCreateView(StudentConfig, BaseCreateView):
    form_class = StudentForm

class StudentUpdateView(StudentConfig, BaseUpdateView):
    form_class = StudentForm

class StudentDeleteView(StudentConfig, BaseDeleteView):
    pass


class StudentDetailView(StaffRequiredMixin, DetailView):
    """All the information of one student + his guarantors."""
    model = Student
    queryset = Student.objects.select_related("university", "period", "user")
    template_name = "sec1/student_detail.html"
    context_object_name = "student"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # related_name="guarantees" (in the Guarantees model)
        ctx["guarantees"] = self.object.guarantees.select_related("guarantor")
        return ctx


# ===============================================================
# PART 13: GUARANTOR
# ===============================================================
class GuarantorConfig:
    model = Guarantor
    title = "Guarantors"
    item_name = "Guarantor"
    url_prefix = "guarantor"
    ordering = ["last_name", "first_name"]
    columns = [
        ("First name", "first_name"), ("Last name", "last_name"),
        ("Phone", "phone"), ("Email", "email"), ("Address", "address"),
    ]
    search_fields = ["first_name", "last_name", "email", "phone"]


class GuarantorListView(GuarantorConfig, BaseListView):
    pass

class GuarantorPrintView(GuarantorConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class GuarantorCreateView(GuarantorConfig, BaseCreateView):
    form_class = GuarantorForm

class GuarantorUpdateView(GuarantorConfig, BaseUpdateView):
    form_class = GuarantorForm

class GuarantorDeleteView(GuarantorConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 14: GUARANTEES (link student - guarantor)
# This table has a COMPOSITE KEY (student_id + guarantor_id).
# So the URLs have 2 ids, and we find the object ourselves.
# ===============================================================
class GuaranteeConfig:
    model = Guarantees
    title = "Guarantees (student - guarantor)"
    item_name = "Guarantee"
    url_prefix = "guarantee"
    ordering = ["student__last_name", "student__first_name", "guarantor__last_name"]
    select_related = ["student", "guarantor"]
    columns = [
        ("Student no.", "student.student_number"),
        ("Student", "student"),                 # shows __str__ of the student
        ("Guarantor", "guarantor"),
        ("Relationship", "relationship"),
        ("Verification", "verification_status"),
    ]
    search_fields = [
        "student__first_name", "student__last_name", "student__student_number",
        "guarantor__first_name", "guarantor__last_name",
    ]
    filters = [("verification_status", "Verification"), ("relationship", "Relationship")]

    # The links of one row need the 2 ids of the key
    def get_url_args(self, obj):
        return [obj.student_id, obj.guarantor_id]


class GuaranteeLookupMixin:
    """Finds the record with the 2 ids of the URL (replaces the pk lookup)."""
    def get_object(self, queryset=None):
        return get_object_or_404(
            Guarantees,
            student_id=self.kwargs["student_id"],
            guarantor_id=self.kwargs["guarantor_id"],
        )


class GuaranteeListView(GuaranteeConfig, BaseListView):
    pass

class GuaranteePrintView(GuaranteeConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class GuaranteeCreateView(GuaranteeConfig, BaseCreateView):
    form_class = GuaranteesForm

    # The student page has a link "...create/?student=5".
    # We use it to pre-select the student in the form.
    def get_initial(self):
        initial = super().get_initial()
        student_id = self.request.GET.get("student", "")
        if student_id.isdigit():
            initial["student"] = int(student_id)
        return initial

# The lookup mixin goes BEFORE the base class, so its get_object() wins.
class GuaranteeUpdateView(GuaranteeConfig, GuaranteeLookupMixin, BaseUpdateView):
    form_class = GuaranteesForm

class GuaranteeDeleteView(GuaranteeConfig, GuaranteeLookupMixin, BaseDeleteView):
    pass


# ===============================================================
# PART 15: STATUS
# ===============================================================
class StatusConfig:
    model = Status
    title = "Statuses"
    item_name = "Status"
    url_prefix = "status"
    ordering = ["category", "label"]
    columns = [("Category", "category"), ("Label", "label")]
    search_fields = ["category", "label"]
    filters = [("category", "Category")]


class StatusListView(StatusConfig, BaseListView):
    pass

class StatusPrintView(StatusConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class StatusCreateView(StatusConfig, BaseCreateView):
    form_class = StatusForm

class StatusUpdateView(StatusConfig, BaseUpdateView):
    form_class = StatusForm

class StatusDeleteView(StatusConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 16: INCIDENT CATEGORY
# ===============================================================
class IncidentCategoryConfig:
    model = IncidentCategory
    title = "Incident categories"
    item_name = "Incident category"
    url_prefix = "incident_category"
    ordering = ["label"]
    columns = [("Label", "label")]
    search_fields = ["label"]


class IncidentCategoryListView(IncidentCategoryConfig, BaseListView):
    pass

class IncidentCategoryPrintView(IncidentCategoryConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class IncidentCategoryCreateView(IncidentCategoryConfig, BaseCreateView):
    form_class = IncidentCategoryForm

class IncidentCategoryUpdateView(IncidentCategoryConfig, BaseUpdateView):
    form_class = IncidentCategoryForm

class IncidentCategoryDeleteView(IncidentCategoryConfig, BaseDeleteView):
    pass


# ===============================================================
# PART 17: COMPLAINT TYPE
# ===============================================================
class ComplaintTypeConfig:
    model = ComplaintType
    title = "Complaint types"
    item_name = "Complaint type"
    url_prefix = "complaint_type"
    ordering = ["label"]
    columns = [("Label", "label")]
    search_fields = ["label"]


class ComplaintTypeListView(ComplaintTypeConfig, BaseListView):
    pass

class ComplaintTypePrintView(ComplaintTypeConfig, BaseListView):
    template_name = "sec1/generic_print.html"
    paginate_by = None

class ComplaintTypeCreateView(ComplaintTypeConfig, BaseCreateView):
    form_class = ComplaintTypeForm

class ComplaintTypeUpdateView(ComplaintTypeConfig, BaseUpdateView):
    form_class = ComplaintTypeForm

class ComplaintTypeDeleteView(ComplaintTypeConfig, BaseDeleteView):
    pass
