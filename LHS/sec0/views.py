from django.contrib.auth.decorators import login_required
from django.shortcuts import render

# Create your views here.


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
    return render(request, "sec0/dashboard.html", {"stats": stats})