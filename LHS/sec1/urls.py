# ---------------------------------------------------------------
# urls.py (inside sec1)
# Each path links a web address to a view.
# ---------------------------------------------------------------

from django.urls import path
from . import views

# app_name creates a "namespace".
# We write {% url 'sec1:residence_list' %} in templates.
app_name = "sec1"

urlpatterns = [
    # /sec1/residences/              -> list with search and filters
    path("residences/", views.ResidenceListView.as_view(), name="residence_list"),

    # /sec1/residences/print/        -> printable list
    path("residences/print/", views.ResidencePrintView.as_view(), name="residence_print"),

    # /sec1/residences/add/          -> create form
    path("residences/add/", views.ResidenceCreateView.as_view(), name="residence_create"),

    # <int:pk> = the id of the residence, example /sec1/residences/3/
    path("residences/<int:pk>/", views.ResidenceDetailView.as_view(), name="residence_detail"),

    # /sec1/residences/3/edit/       -> edit form
    path("residences/<int:pk>/edit/", views.ResidenceUpdateView.as_view(), name="residence_update"),

    # /sec1/residences/3/delete/     -> delete confirmation
    path("residences/<int:pk>/delete/", views.ResidenceDeleteView.as_view(), name="residence_delete"),

    # /sec1/residences/3/deactivate/ -> deactivate (POST only)
    path("residences/<int:pk>/deactivate/", views.ResidenceDeactivateView.as_view(), name="residence_deactivate"),

        # ---------- Shared facility ----------
    path("facilities/", views.SharedFacilityListView.as_view(), name="facility_list"),
    path("facilities/print/", views.SharedFacilityPrintView.as_view(), name="facility_print"),
    path("facilities/add/", views.SharedFacilityCreateView.as_view(), name="facility_create"),
    path("facilities/<int:pk>/edit/", views.SharedFacilityUpdateView.as_view(), name="facility_update"),
    path("facilities/<int:pk>/delete/", views.SharedFacilityDeleteView.as_view(), name="facility_delete"),

    # ---------- Pricing ----------
    path("pricing/", views.PricingListView.as_view(), name="pricing_list"),
    path("pricing/print/", views.PricingPrintView.as_view(), name="pricing_print"),
    path("pricing/add/", views.PricingCreateView.as_view(), name="pricing_create"),
    path("pricing/<int:pk>/edit/", views.PricingUpdateView.as_view(), name="pricing_update"),
    path("pricing/<int:pk>/delete/", views.PricingDeleteView.as_view(), name="pricing_delete"),

    # ---------- Student ----------
    path("students/", views.StudentListView.as_view(), name="student_list"),
    path("students/print/", views.StudentPrintView.as_view(), name="student_print"),
    path("students/add/", views.StudentCreateView.as_view(), name="student_create"),
    path("students/<int:pk>/", views.StudentDetailView.as_view(), name="student_detail"),
    path("students/<int:pk>/edit/", views.StudentUpdateView.as_view(), name="student_update"),
    path("students/<int:pk>/delete/", views.StudentDeleteView.as_view(), name="student_delete"),

    # ---------- Guarantor ----------
    path("guarantors/", views.GuarantorListView.as_view(), name="guarantor_list"),
    path("guarantors/print/", views.GuarantorPrintView.as_view(), name="guarantor_print"),
    path("guarantors/add/", views.GuarantorCreateView.as_view(), name="guarantor_create"),
    path("guarantors/<int:pk>/edit/", views.GuarantorUpdateView.as_view(), name="guarantor_update"),
    path("guarantors/<int:pk>/delete/", views.GuarantorDeleteView.as_view(), name="guarantor_delete"),

    # ---------- Guarantees (composite key: 2 ids in the URL) ----------
    path("guarantees/", views.GuaranteeListView.as_view(), name="guarantee_list"),
    path("guarantees/print/", views.GuaranteePrintView.as_view(), name="guarantee_print"),
    path("guarantees/add/", views.GuaranteeCreateView.as_view(), name="guarantee_create"),
    path("guarantees/<int:student_id>/<int:guarantor_id>/edit/", views.GuaranteeUpdateView.as_view(), name="guarantee_update"),
    path("guarantees/<int:student_id>/<int:guarantor_id>/delete/", views.GuaranteeDeleteView.as_view(), name="guarantee_delete"),

    # ---------- Status ----------
    path("statuses/", views.StatusListView.as_view(), name="status_list"),
    path("statuses/print/", views.StatusPrintView.as_view(), name="status_print"),
    path("statuses/add/", views.StatusCreateView.as_view(), name="status_create"),
    path("statuses/<int:pk>/edit/", views.StatusUpdateView.as_view(), name="status_update"),
    path("statuses/<int:pk>/delete/", views.StatusDeleteView.as_view(), name="status_delete"),

    # ---------- Incident category ----------
    path("incident-categories/", views.IncidentCategoryListView.as_view(), name="incident_category_list"),
    path("incident-categories/print/", views.IncidentCategoryPrintView.as_view(), name="incident_category_print"),
    path("incident-categories/add/", views.IncidentCategoryCreateView.as_view(), name="incident_category_create"),
    path("incident-categories/<int:pk>/edit/", views.IncidentCategoryUpdateView.as_view(), name="incident_category_update"),
    path("incident-categories/<int:pk>/delete/", views.IncidentCategoryDeleteView.as_view(), name="incident_category_delete"),

    # ---------- Complaint type ----------
    path("complaint-types/", views.ComplaintTypeListView.as_view(), name="complaint_type_list"),
    path("complaint-types/print/", views.ComplaintTypePrintView.as_view(), name="complaint_type_print"),
    path("complaint-types/add/", views.ComplaintTypeCreateView.as_view(), name="complaint_type_create"),
    path("complaint-types/<int:pk>/edit/", views.ComplaintTypeUpdateView.as_view(), name="complaint_type_update"),
    path("complaint-types/<int:pk>/delete/", views.ComplaintTypeDeleteView.as_view(), name="complaint_type_delete"),
]
