from django.urls import path
from . import views

app_name = "sec2"
urlpatterns = [path("search/",views.search_accommodation,name="accommodation_search"),
               path("units/<int:unit_id>/", views.unit_detail, name="unit_detail"),]