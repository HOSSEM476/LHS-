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
]