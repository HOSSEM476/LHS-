from django.urls import path
from . import views

app_name = "sec3"

urlpatterns = [
    path("profile/", views.student_profile_view, name="profile"),
    path("documents/upload/", views.upload_document_view, name="upload_document"),
    path("applications/", views.application_list_view, name="application_list"),
    path("applications/new/", views.application_create_view, name="application_create"),
    path("applications/<int:pk>/", views.application_detail_view, name="application_detail"),
    path("applications/<int:pk>/review/", views.application_review_view, name="application_review"),
    path("guarantors/", views.guarantor_manage_view, name="guarantors"),
    path("guarantors/student/<int:student_pk>/", views.guarantor_manage_view, name="guarantors_student"),
    path(
        "guarantors/link/<int:student_id>/<int:guarantor_id>/review/",
        views.guarantor_review_view,
        name="guarantor_review",
    ),
]