from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from sec1.models import Guarantees, Student
from .forms import (
    ApplicationChoiceFormSet,
    ApplicationForm,
    ApplicationReviewForm,
    GuaranteesLinkForm,
    GuarantorForm,
    GuarantorReviewForm,
    StudentDocumentForm,
    StudentProfileForm,
)
from .models import Application, ApplicationStatusLog, StudentDocument


def _is_officer(user):
    role = getattr(user, "role", None)
    return user.is_superuser or role in {
        "ACCOMMODATION_OFFICER",
        "RESIDENCE_MANAGER",
        "RECEPTION",
    }


def _get_student_for_user(user):
    return Student.objects.filter(user=user).first()


@login_required
def student_profile_view(request):
    student = _get_student_for_user(request.user)
    if not student:
        if _is_officer(request.user):
            messages.info(request, "No student profile is linked to this staff account; redirected to applications.")
            return redirect("sec3:application_list")
        messages.error(request, "No student profile is linked to your account yet.")
        return redirect("sec3:application_create")

    if request.method == "POST":
        form = StudentProfileForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student profile updated.")
            return redirect("sec3:profile")
    else:
        form = StudentProfileForm(instance=student)

    documents = StudentDocument.objects.filter(student=student).order_by("-uploaded_at")
    applications = Application.objects.filter(student=student).order_by("-created_at")
    return render(
        request,
        "sec3/profile.html",
        {
            "form": form,
            "student": student,
            "documents": documents,
            "applications": applications,
        },
    )


@login_required
def upload_document_view(request):
    student = _get_student_for_user(request.user)
    if not student and not _is_officer(request.user):
        messages.error(request, "No student profile is linked to your account yet.")
        return redirect("sec3:application_list")

    if request.method == "POST":
        form = StudentDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            target_student = student or (doc.application.student if doc.application else None)
            if not target_student:
                messages.error(request, "Please select a linked application or associate a student before uploading.")
                return render(request, "sec3/upload_document.html", {"form": form})
            doc.student = target_student
            doc.save()
            messages.success(request, "Document uploaded.")
            return redirect("sec3:profile")
    else:
        form = StudentDocumentForm()
    return render(request, "sec3/upload_document.html", {"form": form})


@login_required
def application_list_view(request):
    if _is_officer(request.user):
        apps = Application.objects.select_related("student", "status").order_by("-created_at")
    else:
        student = _get_student_for_user(request.user)
        apps = Application.objects.filter(student=student).select_related("status").order_by("-created_at")
    return render(request, "sec3/application_list.html", {"applications": apps})


@login_required
@transaction.atomic
def application_create_view(request):
    student = _get_student_for_user(request.user)
    if not student and not _is_officer(request.user):
        messages.error(request, "Please complete your student profile before submitting an application.")
        return redirect("sec3:application_list")

    if request.method == "POST":
        form = ApplicationForm(request.POST)
        formset = ApplicationChoiceFormSet(request.POST)
        target_student = student
        if _is_officer(request.user) and request.POST.get("student_id"):
            target_student = get_object_or_404(Student, pk=request.POST["student_id"])

        if form.is_valid() and formset.is_valid() and target_student:
            app = form.save(commit=False)
            app.student = target_student
            app.submitted_by = request.user
            app.save()
            formset.instance = app
            formset.save()
            messages.success(request, "Accommodation application submitted.")
            return redirect("sec3:application_detail", pk=app.pk)
    else:
        form = ApplicationForm()
        formset = ApplicationChoiceFormSet()

    students = Student.objects.all() if _is_officer(request.user) else None
    return render(
        request,
        "sec3/application_form.html",
        {"form": form, "formset": formset, "students": students},
    )


@login_required
def application_detail_view(request, pk):
    app = get_object_or_404(
        Application.objects.select_related("student", "status", "preferred_residence", "accommodation_type"),
        pk=pk,
    )
    student = _get_student_for_user(request.user)
    if not _is_officer(request.user) and app.student != student:
        messages.error(request, "You are not allowed to view this application.")
        return redirect("sec3:application_list")

    guarantees = Guarantees.objects.filter(student=app.student).select_related("guarantor")
    logs = ApplicationStatusLog.objects.filter(application=app).order_by("-changed_at")
    return render(
        request,
        "sec3/application_detail.html",
        {"application": app, "guarantees": guarantees, "logs": logs},
    )


@login_required
@transaction.atomic
def application_review_view(request, pk):
    if not _is_officer(request.user):
        messages.error(request, "This page is restricted to accommodation officers.")
        return redirect("sec3:application_list")

    app = get_object_or_404(Application, pk=pk)
    old_status = app.status

    if request.method == "POST":
        form = ApplicationReviewForm(request.POST, instance=app)
        if form.is_valid():
            updated = form.save(commit=False)
            updated.reviewed_by = request.user
            updated.decision_date = timezone.now()
            updated.save()
            ApplicationStatusLog.objects.create(
                application=updated,
                old_status=old_status,
                new_status=updated.status,
                comment=updated.officer_comments,
                changed_by=request.user,
            )
            messages.success(request, "Application status updated.")
            return redirect("sec3:application_detail", pk=app.pk)
    else:
        form = ApplicationReviewForm(instance=app)

    return render(request, "sec3/application_review.html", {"form": form, "application": app})


@login_required
@transaction.atomic
def guarantor_manage_view(request, student_pk=None):
    if student_pk and _is_officer(request.user):
        student = get_object_or_404(Student, pk=student_pk)
    else:
        student = _get_student_for_user(request.user)

    if not student:
        messages.error(request, "No student profile is linked to your account to manage guarantors.")
        return redirect("sec3:application_list")

    guarantor_form = GuarantorForm(prefix="g")
    link_form = GuaranteesLinkForm(prefix="l")

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_guarantor":
            guarantor_form = GuarantorForm(request.POST, prefix="g")
            link_form = GuaranteesLinkForm(request.POST, prefix="l")
            if guarantor_form.is_valid() and link_form.is_valid():
                guarantor = guarantor_form.save()
                Guarantees.objects.get_or_create(
                    student=student,
                    guarantor=guarantor,
                    defaults={
                        "relationship": link_form.cleaned_data["relationship"],
                        "verification_status": "Pending",
                    },
                )
                messages.success(request, "Guarantor added and linked to the student.")
                return redirect("sec3:guarantors")
        elif action == "link_existing":
            link_form = GuaranteesLinkForm(request.POST, prefix="l")
            if link_form.is_valid():
                existing_guarantor = link_form.cleaned_data.get("guarantor")
                if not existing_guarantor:
                    link_form.add_error("guarantor", "Please select an existing guarantor to link.")
                else:
                    Guarantees.objects.get_or_create(
                        student=student,
                        guarantor=existing_guarantor,
                        defaults={
                            "relationship": link_form.cleaned_data["relationship"],
                            "verification_status": "Pending",
                        },
                    )
                    messages.success(request, "Existing guarantor linked to the student.")
                    return redirect("sec3:guarantors")

    links = Guarantees.objects.filter(student=student).select_related("guarantor")
    return render(
        request,
        "sec3/guarantors.html",
        {
            "student": student,
            "guarantor_form": guarantor_form,
            "link_form": link_form,
            "links": links,
        },
    )


@login_required
def guarantor_review_view(request, student_id, guarantor_id):
    if not _is_officer(request.user):
        messages.error(request, "You are not allowed to review guarantors.")
        return redirect("sec3:application_list")

    link = get_object_or_404(Guarantees, student_id=student_id, guarantor_id=guarantor_id)
    if request.method == "POST":
        form = GuarantorReviewForm(request.POST, instance=link)
        if form.is_valid():
            form.save()
            messages.success(request, "Guarantor verification status updated.")
            return redirect("sec3:guarantors_student", student_pk=link.student_id)
    else:
        form = GuarantorReviewForm(instance=link)
    return render(request, "sec3/guarantor_review.html", {"form": form, "link": link})