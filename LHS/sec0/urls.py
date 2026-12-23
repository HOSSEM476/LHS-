from django.urls import path
from . import views

app_name = "sec0"

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
]