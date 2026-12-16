"""User accounts for FoodBridge."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """A FoodBridge user with one of three roles."""

    class Role(models.TextChoices):
        DONOR = "DONOR", "Food donor"
        CHARITY = "CHARITY", "Recipient organisation"
        ADMIN = "ADMIN", "FoodBridge administrator"

    # Decision SD-05: an email address can only be registered once.
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=Role.choices)
    organisation_name = models.CharField(max_length=150, blank=True)

    REQUIRED_FIELDS = ["email", "role"]

    def __str__(self):
        return self.username
