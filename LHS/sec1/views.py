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

from django.contrib import messages                  # success / error messages
from django.db.models import Q                        # search in several fields (OR)
from django.db.models.deletion import ProtectedError  # raised by on_delete=PROTECT
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse                       # builds a URL from its name
from django.views import View
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)
from .forms import (
    ResidenceForm, UniversityForm, AcademicPeriodForm, AccommodationTypeForm,
)
from .mixins import StaffRequiredMixin
from .models import Residence, University, AcademicPeriod, AccommodationType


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
    paginate_by = 10          # 10 rows per page

    columns = []              # list of (column title, model attribute)
    search_fields = []        # model fields used by the search box

    # NEW (CHANGE 3): list of (model field, label), one drop-down each.
    # Example: [("borough", "Borough"), ("status", "Status")]
    filters = []

    # NEW (CHANGE 3): foreign keys to load in the SAME SQL query.
    # Without it, Django makes one extra query for each row (slow).
    select_related = []

    def get_queryset(self):
        # super() gives all the records, already sorted with "ordering"
        qs = super().get_queryset()

        # NEW (CHANGE 3): load the related tables in one query
        if self.select_related:
            qs = qs.select_related(*self.select_related)

        # SEARCH BOX: field1 contains q OR field2 contains q ...
        # .strip() removes spaces at the start and at the end.
        q = self.request.GET.get("q", "").strip()
        if q:
            condition = Q()
            for field in self.search_fields:
                # icontains = "contains", without capital letters problem
                # "|=" means OR
                condition |= Q(**{f"{field}__icontains": q})
            qs = qs.filter(condition)

        # NEW (CHANGE 3) - FILTERS: each chosen value adds an AND condition.
        # If the user left "All", the value is empty and we skip it.
        for field, _label in self.filters:
            value = self.request.GET.get(field, "")
            if value:
                qs = qs.filter(**{field: value})
        return qs

    @staticmethod
    def get_cell(obj, attr):
        # Read one attribute and prepare it for the table
        value = getattr(obj, attr)
        if value is None or value == "":
            return "-"                          # empty value (example: no manager)
        if isinstance(value, bool):             # True/False becomes Yes/No
            return "Yes" if value else "No"
        return value

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # Column titles for the table header
        ctx["headers"] = [header for header, _ in self.columns]

        # One row = the object (for the links) + the list of cell values.
        # ctx["object_list"] has only the records of the current page.
        ctx["rows"] = [
            {"obj": obj, "cells": [self.get_cell(obj, attr) for _, attr in self.columns]}
            for obj in ctx["object_list"]
        ]

        # We send back the search text, so the box keeps its value
        ctx["q"] = self.request.GET.get("q", "")

        # NEW (CHANGE 3): data to draw each filter drop-down.
        # "options" = the different values found in the database.
        ctx["filter_boxes"] = [
            {
                "name": field,
                "label": label,
                "options": self.model.objects.values_list(field, flat=True)
                                             .distinct().order_by(field),
                "selected": self.request.GET.get(field, ""),   # keeps the choice
            }
            for field, label in self.filters
        ]

        # NEW (CHANGE 3): search + filters as URL text, WITHOUT the page number.
        # The page links and the print link use it to keep the filters.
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