from django.urls import path
from . import views

app_name = "sec2"
urlpatterns = [path("search/",views.search_accommodation,name="accommodation_search"),
               path("units/<int:unit_id>/", views.unit_detail, name="unit_detail"),
               path("shortlist/add/<int:unit_id>/", views.add_to_shortlist, name="add_to_shortlist"),
               path("shortlist/remove/<int:unit_id>/", views.remove_from_shortlist, name="remove_from_shortlist"),]