"""Views for food listings."""

from django.contrib import messages
from django.shortcuts import redirect, render

from accounts.decorators import role_required
from accounts.models import User

from .forms import ListingForm


@role_required(User.Role.DONOR)
def create_listing(request):
    """US-03: a donor offers surplus food for collection."""
    form = ListingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        listing = form.save(commit=False)
        listing.donor = request.user
        listing.save()
        messages.success(request, f"Listing created: {listing}")
        return redirect("accounts:donor_area")
    return render(request, "listings/listing_form.html", {"form": form})
