from datetime import timedelta
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import AccommodationSearchForm, StayCostEstimateForm
from .models import AccommodationRate, AccommodationUnit


def get_shortlisted_units(request):
    """Return shortlisted AccommodationUnit objects in the order they were added."""
    unit_ids = request.session.get("shortlisted_unit_ids", [])
    if not unit_ids:
        return []
    units_by_id = AccommodationUnit.objects.in_bulk(unit_ids)
    return [units_by_id[uid] for uid in unit_ids if uid in units_by_id]


def search_accommodation(request):

    form = AccommodationSearchForm(request.GET or None)

    units = AccommodationUnit.objects.filter(
        is_active=True,
        current_status=AccommodationUnit.Status.AVAILABLE,
    )

    if form.is_valid():

        borough = form.cleaned_data.get("borough")
        postcode = form.cleaned_data.get("postcode")
        residence = form.cleaned_data.get("residence")
        max_budget = form.cleaned_data.get("max_budget")
        room_type = form.cleaned_data.get("room_type")
        private_bathroom = form.cleaned_data.get("private_bathroom")
        facilities = form.cleaned_data.get("facilities")
        step_free_access = form.cleaned_data.get("step_free_access")
        arrival_date = form.cleaned_data.get("arrival_date")
        length_of_stay = form.cleaned_data.get("length_of_stay")

        request.session["application_prefs"] = {
            "borough": borough or "",
            "residence_id": residence.id if residence else None,
            "max_budget": str(max_budget) if max_budget is not None else "",
            "room_type": room_type or "",
            "private_bathroom": private_bathroom or "",
            "step_free_access": step_free_access or "",
            "facilities": facilities or "",
            "arrival_date": arrival_date.isoformat() if arrival_date else "",
            "length_of_stay": length_of_stay,
        }

        if borough:
            units = units.filter(residence__borough__icontains=borough)

        if postcode:
            units = units.filter(residence__postcode__icontains=postcode)

        if residence:
            units = units.filter(residence=residence)

        if max_budget is not None:
            units = units.filter(reference_rate__lte=max_budget)

        if room_type:
            units = units.filter(unit_type=room_type)

        if private_bathroom:
            units = units.filter(has_private_bathroom=(private_bathroom == "yes"))

        if facilities:
            units = units.filter(facilities__icontains=facilities)

        if step_free_access:
            units = units.filter(has_step_free_access=(step_free_access == "yes"))

        if arrival_date and length_of_stay:
            departure_date = arrival_date + timedelta(days=length_of_stay)

            units = units.filter(available_from__lte=arrival_date).exclude(available_from__isnull=True)

            units = units.filter(
                booking_periods__is_active=True,
                booking_periods__start_date__lte=arrival_date,
                booking_periods__end_date__gte=departure_date,
            )

            units = units.exclude(
                unavailability_periods__start_date__lt=departure_date,
                unavailability_periods__end_date__gt=arrival_date,
            )

            units = units.distinct()

    return render(
        request,
        "sec2/search.html",
        {
            "form": form,
            "units": units,
            "shortlisted_units": get_shortlisted_units(request),
            "shortlisted_ids": request.session.get("shortlisted_unit_ids", []),
        },
    )


def unit_detail(request, unit_id):
    unit = get_object_or_404(AccommodationUnit, pk=unit_id, is_active=True)
    form = StayCostEstimateForm(request.GET or None)

    estimates = []
    searched = False

    if form.is_valid():
        searched = True
        arrival_date = form.cleaned_data["arrival_date"]
        length_of_stay = form.cleaned_data["length_of_stay"]

        matching_rates = AccommodationRate.objects.filter(
            residence=unit.residence,
            unit_type=unit.unit_type,
            is_active=True,
            start_date__lte=arrival_date,
            end_date__gte=arrival_date,
        ).prefetch_related("included_bills")

        for rate in matching_rates:
            estimates.append(rate.estimate_cost(length_of_stay))

    return render(
        request,
        "sec2/unit_detail.html",
        {
            "unit": unit,
            "form": form,
            "estimates": estimates,
            "searched": searched,
            "shortlisted_units": get_shortlisted_units(request),
            "shortlisted_ids": request.session.get("shortlisted_unit_ids", []),
        },
    )


@require_POST
def add_to_shortlist(request, unit_id):
    unit = get_object_or_404(
        AccommodationUnit,
        pk=unit_id,
        is_active=True,
        current_status=AccommodationUnit.Status.AVAILABLE,
    )
    shortlist = request.session.get("shortlisted_unit_ids", [])

    if unit.id not in shortlist:
        if len(shortlist) >= 5:
            messages.warning(request, "You can shortlist up to 5 accommodation choices.")
        else:
            shortlist.append(unit.id)
            request.session["shortlisted_unit_ids"] = shortlist
            messages.success(request, f"{unit.code} added to your application choices.")
    else:
        messages.info(request, f"{unit.code} is already in your choices.")

    next_url = request.POST.get("next")
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect("sec2:unit_detail", unit_id=unit.id)


@require_POST
def remove_from_shortlist(request, unit_id):
    shortlist = request.session.get("shortlisted_unit_ids", [])
    if unit_id in shortlist:
        shortlist.remove(unit_id)
        request.session["shortlisted_unit_ids"] = shortlist
        messages.info(request, "Unit removed from your application choices.")

    next_url = request.POST.get("next")
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect("sec2:accommodation_search")