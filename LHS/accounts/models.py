from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "STUDENT", "Student"
        ACCOMMODATION_OFFICER = "ACCOMMODATION_OFFICER", "Accommodation Officer"
        RESIDENCE_MANAGER = "RESIDENCE_MANAGER", "Residence Manager"
        FINANCE_OFFICER = "FINANCE_OFFICER", "Finance Officer"
        RECEPTION = "RECEPTION", "Reception Staff"
        MAINTENANCE = "MAINTENANCE", "Maintenance Team"

    role = models.CharField(
        max_length=30,
        choices=Role.choices,
        default=Role.STUDENT,
    )