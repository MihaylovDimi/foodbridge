"""Forms for creating food listings."""

from django import forms
from django.utils import timezone

from .models import Listing


class ListingForm(forms.ModelForm):
    """Form a donor fills in to offer surplus food."""

    class Meta:
        model = Listing
        fields = [
            "category",
            "description",
            "quantity",
            "unit",
            "postcode",
            "address",
            "collection_deadline",
        ]
        widgets = {
            "collection_deadline": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
        }
        help_texts = {
            "description": "Optional, for example \"20 loaves of bread\".",
            "collection_deadline": "The latest time the food can be "
            "collected (UK time).",
        }

    def clean_postcode(self):
        """Store postcodes in capitals, as they are written in the UK."""
        return self.cleaned_data["postcode"].strip().upper()

    def clean_collection_deadline(self):
        """US-03 AC3: the collection deadline must be in the future."""
        deadline = self.cleaned_data["collection_deadline"]
        if deadline <= timezone.now():
            raise forms.ValidationError(
                "The collection deadline must be in the future."
            )
        return deadline


class ListingFilterForm(forms.Form):
    """US-04: the filters a charity can use on the available listings."""

    category = forms.ChoiceField(
        choices=[("", "Any category")] + Listing.Category.choices,
        required=False,
    )
    location = forms.CharField(
        max_length=100,
        required=False,
        help_text="Part of a postcode or address, for example CB1 or "
        "Mill Road.",
    )
