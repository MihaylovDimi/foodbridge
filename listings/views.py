"""Views for food listings."""

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import User

from .forms import ListingFilterForm, ListingForm
from .models import Listing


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


@role_required(User.Role.CHARITY)
def available_listings(request):
    """US-04: a charity searches and filters the available listings."""
    listings = Listing.objects.available().select_related("donor")
    form = ListingFilterForm(request.GET or None)
    if form.is_valid():
        category = form.cleaned_data["category"]
        location = form.cleaned_data["location"].strip()
        if category:
            listings = listings.filter(category=category)
        if location:
            listings = listings.filter(
                Q(postcode__icontains=location)
                | Q(address__icontains=location)
            )
    return render(
        request,
        "listings/available_list.html",
        {"form": form, "listings": listings},
    )


@require_POST
@role_required(User.Role.CHARITY)
def reserve_listing(request, pk):
    """US-05 and US-06: a charity reserves an available listing."""
    listing = get_object_or_404(Listing, pk=pk)
    if not listing.reserve(request.user):
        messages.error(request, "This donation is no longer available.")
        return redirect("listings:available")
    messages.success(request, f"Reserved: {listing}")
    return redirect("accounts:charity_area")


@require_POST
@role_required(User.Role.CHARITY)
def cancel_reservation(request, pk):
    """US-07: a charity cancels its own reservation."""
    listing = get_object_or_404(
        Listing,
        pk=pk,
        status=Listing.Status.RESERVED,
        reserved_by=request.user,
    )
    listing.cancel_reservation()
    messages.success(request, f"Reservation cancelled: {listing}")
    return redirect("accounts:charity_area")


@require_POST
@role_required(User.Role.DONOR)
def confirm_collection(request, pk):
    """US-08: a donor confirms that a reserved listing was collected."""
    listing = get_object_or_404(
        Listing,
        pk=pk,
        donor=request.user,
        status=Listing.Status.RESERVED,
    )
    listing.confirm_collected()
    messages.success(request, f"Collection confirmed: {listing}")
    return redirect("accounts:donor_area")


def own_available_listing(request, pk):
    """US-10: only the donor's own listing, and only while Available."""
    return get_object_or_404(
        Listing,
        pk=pk,
        donor=request.user,
        status=Listing.Status.AVAILABLE,
    )


@role_required(User.Role.DONOR)
def edit_listing(request, pk):
    """US-10: a donor corrects an available listing."""
    listing = own_available_listing(request, pk)
    form = ListingForm(request.POST or None, instance=listing)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Listing updated: {listing}")
        return redirect("accounts:donor_area")
    return render(
        request,
        "listings/listing_form.html",
        {"form": form, "editing": True},
    )


@require_POST
@role_required(User.Role.DONOR)
def withdraw_listing(request, pk):
    """US-10: a donor withdraws an available listing."""
    listing = own_available_listing(request, pk)
    listing.withdraw()
    messages.success(request, f"Listing withdrawn: {listing}")
    return redirect("accounts:donor_area")


@role_required(User.Role.ADMIN)
def unresolved_collections(request):
    """US-12: admin view of overdue, unconfirmed reservations."""
    listings = Listing.objects.unresolved().select_related(
        "donor", "reserved_by"
    )
    return render(
        request,
        "listings/unresolved_list.html",
        {"listings": listings},
    )


@role_required(User.Role.ADMIN)
def staff_dashboard(request):
    """US-11: admin dashboard of active listings and scheduled collections."""
    listings = list(
        Listing.objects.active().select_related("donor", "reserved_by")
    )
    scheduled = [
        item for item in listings if item.status == Listing.Status.RESERVED
    ]
    available_count = sum(
        1 for item in listings if item.status == Listing.Status.AVAILABLE
    )
    return render(
        request,
        "listings/dashboard.html",
        {
            "listings": listings,
            "scheduled_collections": scheduled,
            "available_count": available_count,
            "reserved_count": len(scheduled),
        },
    )


@role_required(User.Role.ADMIN)
def donation_report(request):
    """US-13: admin donation report with listing and collected totals."""
    created_count = Listing.objects.count()
    collected_count = Listing.objects.filter(
        status=Listing.Status.COLLECTED
    ).count()
    withdrawn_count = Listing.objects.filter(
        status=Listing.Status.WITHDRAWN
    ).count()
    not_collected_count = Listing.objects.unresolved().count()
    collected_by_unit = Listing.objects.collected_totals_by_unit()
    return render(
        request,
        "listings/report.html",
        {
            "created_count": created_count,
            "collected_count": collected_count,
            "withdrawn_count": withdrawn_count,
            "not_collected_count": not_collected_count,
            "collected_by_unit": collected_by_unit,
        },
    )
