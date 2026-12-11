from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from accounts.models import User
from accounts.permissions import role_required
from .models import UserShortcut


@login_required
def dashboard_view(request):
    shortcuts = UserShortcut.objects.filter(user=request.user)
    context = {
        "user": request.user,
        "shortcuts": shortcuts,
    }
    return render(request, "sec0_dashboard/dashboard.html", context)


@login_required
@role_required(User.Role.RESIDENCE_MANAGER, User.Role.ACCOMMODATION_OFFICER)
def staff_operations_view(request):
    return render(request, "sec0_dashboard/dashboard.html", {"user": request.user})