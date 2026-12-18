"""Step definitions for the food listing scenarios."""

from datetime import timedelta

from behave import then, when
from django.urls import reverse
from django.utils import timezone


def listing_model():
    """Import Listing only when a step runs, after Django is set up."""
    from listings.models import Listing

    return Listing


def post_listing(context, category_label, hours, address):
    Listing = listing_model()
    category = next(
        value for value, label in Listing.Category.choices
        if label == category_label
    )
    deadline = timezone.localtime() + timedelta(hours=hours)
    context.response = context.client.post(
        reverse("listings:create"),
        {
            "category": category,
            "quantity": "20",
            "unit": "ITEMS",
            "postcode": "CB1 2AB",
            "address": address,
            "collection_deadline": deadline.strftime("%Y-%m-%dT%H:%M"),
        },
    )


@when('I create a "{category}" listing collected within {hours:d} hours')
def step_create_listing(context, category, hours):
    post_listing(context, category, hours, "12 Mill Road, Cambridge")


@when('I create a "{category}" listing without an address')
def step_create_listing_without_address(context, category):
    post_listing(context, category, 24, "")


@then('the listing is saved as "{status}"')
def step_listing_saved(context, status):
    listing = listing_model().objects.get()
    assert listing.get_status_display() == status, listing.status


@then("no listing is saved")
def step_no_listing(context):
    assert not listing_model().objects.exists(), "A listing was saved"
