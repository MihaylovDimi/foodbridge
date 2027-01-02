"""Step definitions for the food listing scenarios."""

from datetime import timedelta

from behave import given, then, when
from django.contrib.auth import get_user_model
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


@given("these listings exist:")
def step_listings_exist(context):
    Listing = listing_model()
    donor = get_user_model().objects.create_user(
        username="shopdonor", email="shop@donor.test",
        password="Surplus-food-2026", role="DONOR",
        organisation_name="Test Shop",
    )
    labels = {label: value for value, label in Listing.Category.choices}
    statuses = {label: value for value, label in Listing.Status.choices}
    for row in context.table:
        Listing.objects.create(
            donor=donor,
            category=labels[row["category"]],
            quantity=10,
            unit=Listing.Unit.ITEMS,
            postcode=row["postcode"],
            address="1 Test Street, Cambridge",
            status=statuses[row["status"]],
            collection_deadline=(
                timezone.now() + timedelta(hours=int(row["hours"]))
            ),
        )


@when("I open the available donations page")
def step_open_available(context):
    context.response = context.client.get(reverse("listings:available"))


@when('I filter the available donations by the category "{label}"')
def step_filter_category(context, label):
    Listing = listing_model()
    value = next(v for v, text in Listing.Category.choices if text == label)
    context.response = context.client.get(
        reverse("listings:available"), {"category": value}
    )


@when('I filter the available donations by the location "{location}"')
def step_filter_location(context, location):
    context.response = context.client.get(
        reverse("listings:available"), {"location": location}
    )


@then("I see {count:d} listings")
def step_count_listings(context, count):
    shown = context.response.content.decode().count('<tr class="listing">')
    assert shown == count, f"Expected {count}, saw {shown}"


@then('I see the listing at "{postcode}"')
def step_see_listing(context, postcode):
    assert postcode in context.response.content.decode()


@then('I do not see the listing at "{postcode}"')
def step_not_see_listing(context, postcode):
    assert postcode not in context.response.content.decode()


def listing_at(postcode):
    return listing_model().objects.get(postcode=postcode)


@when('I reserve the listing at "{postcode}"')
def step_reserve(context, postcode):
    listing = listing_at(postcode)
    context.response = context.client.post(
        reverse("listings:reserve", args=[listing.pk]), follow=True
    )


@then('the listing at "{postcode}" is reserved by me')
def step_reserved_by_me(context, postcode):
    listing = listing_at(postcode)
    assert listing.get_status_display() == "Reserved", listing.status
    assert listing.reserved_by.username == "charity", listing.reserved_by


@given('another charity has reserved the listing at "{postcode}"')
def step_other_charity_reserved(context, postcode):
    other = get_user_model().objects.create_user(
        username="othercharity", email="other@charity.test",
        password="Surplus-food-2026", role="CHARITY",
    )
    listing_at(postcode).reserve(other)


@then('the listing at "{postcode}" is not reserved by me')
def step_not_reserved_by_me(context, postcode):
    listing = listing_at(postcode)
    assert listing.reserved_by.username != "charity", "Reserved by me"


@given('I have reserved the listing at "{postcode}"')
def step_i_have_reserved(context, postcode):
    me = get_user_model().objects.get(username="charity")
    listing_at(postcode).reserve(me)


@when('I cancel my reservation of the listing at "{postcode}"')
def step_cancel(context, postcode):
    listing = listing_at(postcode)
    context.response = context.client.post(
        reverse("listings:cancel", args=[listing.pk]), follow=True
    )


@then('the listing at "{postcode}" is available again')
def step_available_again(context, postcode):
    listing = listing_at(postcode)
    assert listing.get_status_display() == "Available", listing.status
    assert listing.reserved_by is None, listing.reserved_by


@given('I have a listing at "{postcode}"')
def step_i_have_listing(context, postcode):
    me = get_user_model().objects.get(username="donor")
    listing_model().objects.create(
        donor=me,
        category="BAKERY",
        quantity=10,
        unit="ITEMS",
        postcode=postcode,
        address="1 Test Street, Cambridge",
        collection_deadline=timezone.now() + timedelta(hours=24),
    )


@given('a charity has reserved my listing at "{postcode}"')
def step_charity_reserved_mine(context, postcode):
    charity = get_user_model().objects.create_user(
        username="foodbank", email="team@foodbank.test",
        password="Surplus-food-2026", role="CHARITY",
        organisation_name="Cambridge Food Bank",
    )
    listing_at(postcode).reserve(charity)


@when('I confirm that the listing at "{postcode}" was collected')
def step_confirm(context, postcode):
    listing = listing_at(postcode)
    context.response = context.client.post(
        reverse("listings:confirm", args=[listing.pk]), follow=True
    )


@then('the listing at "{postcode}" is "{status}"')
def step_listing_status(context, postcode, status):
    listing = listing_at(postcode)
    assert listing.get_status_display() == status, listing.status


@then('I see "{text}"')
def step_see_text(context, text):
    assert text in context.response.content.decode(), f"{text} not shown"


@when('I withdraw my listing at "{postcode}"')
def step_withdraw(context, postcode):
    listing = listing_at(postcode)
    context.response = context.client.post(
        reverse("listings:withdraw", args=[listing.pk]), follow=True
    )


def demo_users():
    User = get_user_model()
    donor, _ = User.objects.get_or_create(
        username="shopdonor",
        defaults={
            "email": "shop@donor.test",
            "role": "DONOR",
            "organisation_name": "Test Shop",
        },
    )
    charity, _ = User.objects.get_or_create(
        username="foodbank",
        defaults={
            "email": "team@foodbank.test",
            "role": "CHARITY",
            "organisation_name": "Cambridge Food Bank",
        },
    )
    return donor, charity


def create_reservation(postcode, hours, collected=False):
    Listing = listing_model()
    donor, charity = demo_users()
    listing = Listing.objects.create(
        donor=donor,
        category="BAKERY",
        quantity=10,
        unit="ITEMS",
        postcode=postcode,
        address="1 Test Street, Cambridge",
        collection_deadline=timezone.now() + timedelta(hours=24),
    )
    listing.reserve(charity)
    if hours < 0:
        Listing.objects.filter(pk=listing.pk).update(
            collection_deadline=timezone.now() + timedelta(hours=hours)
        )
        listing.refresh_from_db()
    if collected:
        listing.confirm_collected()
    return listing


@given('an overdue reservation exists at "{postcode}"')
def step_overdue_reservation(context, postcode):
    create_reservation(postcode, hours=-2)


@given('a collected reservation exists at "{postcode}"')
def step_collected_reservation(context, postcode):
    create_reservation(postcode, hours=-2, collected=True)


@given('a future reservation exists at "{postcode}"')
def step_future_reservation(context, postcode):
    create_reservation(postcode, hours=4)


@given('my listing at "{postcode}" is an overdue reservation')
def step_my_overdue_reservation(context, postcode):
    Listing = listing_model()
    donor = get_user_model().objects.get(username="donor")
    _, charity = demo_users()
    listing = Listing.objects.create(
        donor=donor,
        category="BAKERY",
        quantity=10,
        unit="ITEMS",
        postcode=postcode,
        address="1 Test Street, Cambridge",
        collection_deadline=timezone.now() + timedelta(hours=24),
    )
    listing.reserve(charity)
    Listing.objects.filter(pk=listing.pk).update(
        collection_deadline=timezone.now() - timedelta(hours=2)
    )


@when("I open the unresolved collections page")
def step_open_unresolved(context):
    context.response = context.client.get(reverse("listings:unresolved"))


@given('an available listing exists at "{postcode}" in {hours:d} hours')
def step_available_listing_in_hours(context, postcode, hours):
    Listing = listing_model()
    donor, _ = demo_users()
    Listing.objects.create(
        donor=donor,
        category="BAKERY",
        quantity=10,
        unit="ITEMS",
        postcode=postcode,
        address="1 Test Street, Cambridge",
        collection_deadline=timezone.now() + timedelta(hours=hours),
    )


@given('a reservation exists at "{postcode}" in {hours:d} hours')
def step_reservation_in_hours(context, postcode, hours):
    Listing = listing_model()
    donor, charity = demo_users()
    listing = Listing.objects.create(
        donor=donor,
        category="BAKERY",
        quantity=10,
        unit="ITEMS",
        postcode=postcode,
        address="1 Test Street, Cambridge",
        collection_deadline=timezone.now() + timedelta(hours=hours),
    )
    listing.reserve(charity)


@given('an expired listing exists at "{postcode}"')
def step_expired_listing(context, postcode):
    Listing = listing_model()
    donor, _ = demo_users()
    Listing.objects.create(
        donor=donor,
        category="BAKERY",
        quantity=10,
        unit="ITEMS",
        postcode=postcode,
        address="1 Test Street, Cambridge",
        collection_deadline=timezone.now() - timedelta(hours=2),
    )


@when("I open the staff dashboard")
def step_open_dashboard(context):
    context.response = context.client.get(reverse("listings:dashboard"))


@then('"{first}" appears before "{second}"')
def step_appears_before(context, first, second):
    body = context.response.content.decode()
    assert first in body and second in body, "Expected items not shown"
    assert body.index(first) < body.index(second), (
        f"{first} did not appear before {second}"
    )


@given('a collected listing of {quantity:d} "{unit}" exists at "{postcode}"')
def step_collected_listing_with_unit(context, quantity, unit, postcode):
    Listing = listing_model()
    donor, charity = demo_users()
    listing = Listing.objects.create(
        donor=donor,
        category="BAKERY",
        quantity=quantity,
        unit=unit,
        postcode=postcode,
        address="1 Test Street, Cambridge",
        collection_deadline=timezone.now() + timedelta(hours=4),
    )
    listing.reserve(charity)
    listing.confirm_collected()


@given('a withdrawn listing of {quantity:d} "{unit}" exists at "{postcode}"')
def step_withdrawn_listing_with_unit(context, quantity, unit, postcode):
    Listing = listing_model()
    donor, _ = demo_users()
    listing = Listing.objects.create(
        donor=donor,
        category="BAKERY",
        quantity=quantity,
        unit=unit,
        postcode=postcode,
        address="1 Test Street, Cambridge",
        collection_deadline=timezone.now() + timedelta(hours=4),
    )
    listing.withdraw()


@given(
    'an uncollected reservation of {quantity:d} "{unit}" '
    'exists at "{postcode}"'
)
def step_uncollected_reservation_with_unit(context, quantity, unit, postcode):
    Listing = listing_model()
    donor, charity = demo_users()
    listing = Listing.objects.create(
        donor=donor,
        category="BAKERY",
        quantity=quantity,
        unit=unit,
        postcode=postcode,
        address="1 Test Street, Cambridge",
        collection_deadline=timezone.now() + timedelta(hours=4),
    )
    listing.reserve(charity)
    Listing.objects.filter(pk=listing.pk).update(
        collection_deadline=timezone.now() - timedelta(hours=2)
    )


@when("I open the donation report")
def step_open_report(context):
    context.response = context.client.get(reverse("listings:report"))
