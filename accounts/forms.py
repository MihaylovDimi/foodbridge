"""Forms for registering FoodBridge users."""

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class RegistrationForm(UserCreationForm):
    """Registration form shared by donors and charities.

    The role is not a field on the form: the view sets it, so a user
    cannot choose a role they are not allowed to have.
    """

    email = forms.EmailField(required=True)
    organisation_name = forms.CharField(max_length=150, required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "organisation_name")

    def clean_email(self):
        """Reject an email that is already registered, in any letter case."""
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email address already exists."
            )
        return email
