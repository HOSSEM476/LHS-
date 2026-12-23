from django.conf import settings
from django.db import models


class UserShortcut(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="shortcuts",
    )
    label = models.CharField(max_length=60)
    url = models.CharField(max_length=200, default="#")

    def __str__(self):
        return f"{self.user.username}: {self.label}"