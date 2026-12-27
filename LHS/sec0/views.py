from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
# Create your views here.

DEFAULT_SHORTCUTS = [
    {"label": "New Reservation", "url": reverse_lazy("sec2:accommodation_search")},
    {"label": "Applications", "url": "#"},
    {"label": "Rooms", "url": "#"},
    {"label": "Maintenance", "url": "#"},
    
]


@login_required
def dashboard_view(request):
    # Placeholder counts until sec1–sec6 models are created
    stats = {
        "applications": 0,
        "residences": 0,
        "available_rooms": 0,
        "pending_applications": 0,
        "unpaid_invoices": 0,
        "overdue_payments": 0,
        "checkins_today": 0,
        "checkouts_today": 0,
        "open_work_orders": 0,
        "urgent_issues": 0,
    }
    context = {
        "stats": stats,
        "default_shortcuts": DEFAULT_SHORTCUTS,
    }
    return render(request, "sec0/dashboard.html", context)

