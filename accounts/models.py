"""User accounts for FoodBridge."""

from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import ASCIIUsernameValidator
from django.db import models

# BUG-01: only Latin letters, so two usernames cannot look the same while
# using different alphabets (for example a Cyrillic "е" and a Latin "e").
LATIN_USERNAME_VALIDATOR = ASCIIUsernameValidator(
    message=(
        "Enter a valid username. Use only Latin letters (a-z, A-Z), "
        "numbers and @/./+/-/_ characters."
    )
)


class User(AbstractUser):
    """A FoodBridge user with one of three roles."""

    class Role(models.TextChoices):
        DONOR = "DONOR", "Food donor"
        CHARITY = "CHARITY", "Recipient organisation"
        ADMIN = "ADMIN", "FoodBridge administrator"

    username = models.CharField(
        "username",
        max_length=150,
        unique=True,
        help_text=(
            "Required. 150 characters or fewer. Latin letters, numbers "
            "and @/./+/-/_ only."
        ),
        validators=[LATIN_USERNAME_VALIDATOR],
        error_messages={"unique": "A user with that username already exists."},
    )
    # Decision SD-05: an email address can only be registered once.
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=Role.choices)
    organisation_name = models.CharField(max_length=150, blank=True)

    REQUIRED_FIELDS = ["email", "role"]

    def __str__(self):
        return self.username
