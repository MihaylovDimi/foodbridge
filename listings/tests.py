"""Unit tests for food listings."""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Listing

User = get_user_model()


def deadline_in(hours):
    """A deadline in the datetime-local format the browser sends."""
    moment = timezone.localtime() + timedelta(hours=hours)
    return moment.strftime("%Y-%m-%dT%H:%M")


def valid_listing(**changes):
    details = {
        "category": "BAKERY",
        "description": "20 loaves of bread",
        "quantity": "20",
        "unit": "ITEMS",
        "postcode": "cb1 2ab",
        "address": "12 Mill Road, Cambridge",
        "collection_deadline": deadline_in(hours=24),
    }
    details.update(changes)
    return details


class CreateListingTests(TestCase):
    """US-03: a donor creates a food listing."""

    def setUp(self):
        self.url = reverse("listings:create")
        self.donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        self.client.force_login(self.donor)

    def test_ac1_valid_listing_is_saved_as_available(self):
        response = self.client.post(self.url, valid_listing())
        listing = Listing.objects.get()
        self.assertEqual(listing.donor, self.donor)
        self.assertEqual(listing.status, Listing.Status.AVAILABLE)
        self.assertEqual(listing.quantity, Decimal("20"))
        self.assertEqual(listing.postcode, "CB1 2AB")
        self.assertRedirects(response, reverse("accounts:donor_area"))

    def test_ac1_new_listing_appears_in_the_donor_area(self):
        self.client.post(self.url, valid_listing())
        response = self.client.get(reverse("accounts:donor_area"))
        self.assertContains(response, "20 loaves of bread")

    def test_ac2_missing_address_is_rejected(self):
        self.client.post(self.url, valid_listing(address=""))
        self.assertFalse(Listing.objects.exists())

    def test_ac2_missing_deadline_is_rejected(self):
        self.client.post(self.url, valid_listing(collection_deadline=""))
        self.assertFalse(Listing.objects.exists())

    def test_ac3_deadline_in_the_past_is_rejected(self):
        details = valid_listing(collection_deadline=deadline_in(hours=-1))
        response = self.client.post(self.url, details)
        self.assertContains(response, "must be in the future")
        self.assertFalse(Listing.objects.exists())

    def test_category_outside_the_fixed_list_is_rejected(self):
        self.client.post(self.url, valid_listing(category="TOYS"))
        self.assertFalse(Listing.objects.exists())

    def test_quantity_of_zero_is_rejected(self):
        self.client.post(self.url, valid_listing(quantity="0"))
        self.assertFalse(Listing.objects.exists())

    def test_invalid_postcode_is_rejected(self):
        response = self.client.post(self.url, valid_listing(postcode="12345"))
        self.assertContains(response, "valid UK postcode")
        self.assertFalse(Listing.objects.exists())


class ListingAccessTests(TestCase):
    """Decision SD-06: only donors can create listings."""

    def test_charity_is_refused(self):
        charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        self.client.force_login(charity)
        response = self.client.get(reverse("listings:create"))
        self.assertEqual(response.status_code, 403)

    def test_visitor_who_is_not_logged_in_is_sent_to_login(self):
        response = self.client.get(reverse("listings:create"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)


def make_listing(donor, hours=24, **changes):
    """Create a listing directly, without the form checks."""
    details = {
        "donor": donor,
        "category": Listing.Category.BAKERY,
        "quantity": Decimal("20"),
        "unit": Listing.Unit.ITEMS,
        "postcode": "CB1 2AB",
        "address": "12 Mill Road, Cambridge",
        "collection_deadline": timezone.now() + timedelta(hours=hours),
    }
    details.update(changes)
    return Listing.objects.create(**details)


class AvailableListingsTests(TestCase):
    """US-04: a charity searches and filters available donations."""

    def setUp(self):
        self.url = reverse("listings:available")
        self.donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        self.client.force_login(charity)

    def shown(self, response):
        return list(response.context["listings"])

    def test_ac1_shows_only_available_listings_with_a_future_deadline(self):
        available = make_listing(self.donor)
        make_listing(self.donor, status=Listing.Status.RESERVED)
        make_listing(self.donor, status=Listing.Status.COLLECTED)
        make_listing(self.donor, hours=-2)  # expired
        response = self.client.get(self.url)
        self.assertEqual(self.shown(response), [available])

    def test_ac2_filters_by_category(self):
        bread = make_listing(self.donor)
        make_listing(self.donor, category=Listing.Category.DAIRY)
        response = self.client.get(self.url, {"category": "BAKERY"})
        self.assertEqual(self.shown(response), [bread])

    def test_ac2_filters_by_part_of_the_postcode(self):
        make_listing(self.donor, postcode="CB1 2AB")
        north = make_listing(self.donor, postcode="CB4 1XY")
        response = self.client.get(self.url, {"location": "cb4"})
        self.assertEqual(self.shown(response), [north])

    def test_ac2_filters_by_part_of_the_address(self):
        mill_road = make_listing(self.donor, address="12 Mill Road")
        make_listing(self.donor, address="3 Hills Road")
        response = self.client.get(self.url, {"location": "mill"})
        self.assertEqual(self.shown(response), [mill_road])

    def test_ac3_no_match_shows_a_message(self):
        make_listing(self.donor)
        response = self.client.get(self.url, {"category": "DAIRY"})
        self.assertContains(response, "No matching donations were found.")

    def test_donor_is_refused(self):
        self.client.force_login(self.donor)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)


class ReserveListingTests(TestCase):
    """US-05: a charity reserves an available listing."""

    def setUp(self):
        self.donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        self.charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="CHARITY",
            organisation_name="Cambridge Food Bank",
        )
        self.listing = make_listing(self.donor)
        self.url = reverse("listings:reserve", args=[self.listing.pk])
        self.client.force_login(self.charity)

    def test_ac1_reserving_marks_the_listing_reserved_by_the_charity(self):
        response = self.client.post(self.url)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.RESERVED)
        self.assertEqual(self.listing.reserved_by, self.charity)
        self.assertIsNotNone(self.listing.reserved_at)
        self.assertRedirects(response, reverse("accounts:charity_area"))

    def test_ac2_reserved_listing_is_no_longer_available(self):
        self.client.post(self.url)
        response = self.client.get(reverse("listings:available"))
        self.assertEqual(list(response.context["listings"]), [])

    def test_ac3_charity_sees_its_reservation_on_its_page(self):
        self.client.post(self.url)
        response = self.client.get(reverse("accounts:charity_area"))
        self.assertContains(response, "12 Mill Road, Cambridge")

    def test_ac4_donor_cannot_reserve(self):
        self.client.force_login(self.donor)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 403)

    def test_reserving_needs_a_post_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 405)


class ReservationConflictTests(TestCase):
    """US-06: duplicate and invalid reservations are refused."""

    def setUp(self):
        donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        self.first = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        self.second = User.objects.create_user(
            username="shelter",
            email="team@shelter.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        self.listing = make_listing(donor)
        self.expired = make_listing(donor, hours=-1)
        self.client.force_login(self.second)

    def reserve(self, listing):
        url = reverse("listings:reserve", args=[listing.pk])
        return self.client.post(url, follow=True)

    def test_ac1_already_reserved_listing_is_refused_with_a_message(self):
        self.listing.reserve(self.first)
        response = self.reserve(self.listing)
        self.assertContains(response, "This donation is no longer available.")
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.reserved_by, self.first)

    def test_ac2_expired_listing_cannot_be_reserved(self):
        response = self.reserve(self.expired)
        self.assertContains(response, "This donation is no longer available.")
        self.expired.refresh_from_db()
        self.assertEqual(self.expired.status, Listing.Status.AVAILABLE)
        self.assertIsNone(self.expired.reserved_by)

    def test_ac3_only_one_of_two_simultaneous_reservations_succeeds(self):
        # Both charities load the same listing before either reserves it.
        seen_by_first = Listing.objects.get(pk=self.listing.pk)
        seen_by_second = Listing.objects.get(pk=self.listing.pk)
        self.assertTrue(seen_by_first.reserve(self.first))
        self.assertFalse(seen_by_second.reserve(self.second))
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.reserved_by, self.first)


class CancelReservationTests(TestCase):
    """US-07: a charity cancels its own reservation."""

    def setUp(self):
        self.donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        self.charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        self.listing = make_listing(self.donor)
        self.listing.reserve(self.charity)
        self.client.force_login(self.charity)

    def cancel(self, listing):
        url = reverse("listings:cancel", args=[listing.pk])
        return self.client.post(url)

    def test_ac1_cancelling_makes_the_listing_available_again(self):
        response = self.cancel(self.listing)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.AVAILABLE)
        self.assertIsNone(self.listing.reserved_by)
        self.assertIsNone(self.listing.reserved_at)
        self.assertRedirects(response, reverse("accounts:charity_area"))
        available = self.client.get(reverse("listings:available"))
        self.assertEqual(list(available.context["listings"]), [self.listing])

    def test_ac2_cancelled_listing_past_its_deadline_is_not_available(self):
        Listing.objects.filter(pk=self.listing.pk).update(
            collection_deadline=timezone.now() - timedelta(hours=1)
        )
        self.cancel(self.listing)
        available = self.client.get(reverse("listings:available"))
        self.assertEqual(list(available.context["listings"]), [])

    def test_ac3_charity_cannot_cancel_another_charitys_reservation(self):
        other = User.objects.create_user(
            username="shelter",
            email="team@shelter.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        self.client.force_login(other)
        response = self.cancel(self.listing)
        self.assertEqual(response.status_code, 404)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.reserved_by, self.charity)

    def test_charity_page_has_a_cancel_button(self):
        response = self.client.get(reverse("accounts:charity_area"))
        url = reverse("listings:cancel", args=[self.listing.pk])
        self.assertContains(response, url)


class ConfirmCollectionTests(TestCase):
    """US-08: a donor confirms that a reserved listing was collected."""

    def setUp(self):
        self.donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        self.charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        self.listing = make_listing(self.donor)
        self.listing.reserve(self.charity)
        self.client.force_login(self.donor)

    def confirm(self, listing):
        url = reverse("listings:confirm", args=[listing.pk])
        return self.client.post(url)

    def test_ac1_donor_confirms_a_reserved_listing_as_collected(self):
        response = self.confirm(self.listing)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.COLLECTED)
        self.assertRedirects(response, reverse("accounts:donor_area"))

    def test_ac2_an_available_listing_cannot_be_confirmed(self):
        available = make_listing(self.donor)
        response = self.confirm(available)
        self.assertEqual(response.status_code, 404)
        available.refresh_from_db()
        self.assertEqual(available.status, Listing.Status.AVAILABLE)

    def test_ac3_donor_cannot_confirm_another_donors_listing(self):
        other = User.objects.create_user(
            username="bakery",
            email="team@bakery.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        self.client.force_login(other)
        response = self.confirm(self.listing)
        self.assertEqual(response.status_code, 404)

    def test_ac4_charity_cannot_confirm(self):
        self.client.force_login(self.charity)
        response = self.confirm(self.listing)
        self.assertEqual(response.status_code, 403)

    def test_donor_page_has_a_confirm_button(self):
        response = self.client.get(reverse("accounts:donor_area"))
        url = reverse("listings:confirm", args=[self.listing.pk])
        self.assertContains(response, url)


class ListingStatusTests(TestCase):
    """US-09: everyone sees the current status of a listing."""

    def setUp(self):
        self.donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role="DONOR",
            organisation_name="Mill Road Greengrocer",
        )
        self.charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="CHARITY",
            organisation_name="Cambridge Food Bank",
        )

    def test_ac1_donor_sees_which_charity_reserved_the_listing(self):
        make_listing(self.donor).reserve(self.charity)
        self.client.force_login(self.donor)
        response = self.client.get(reverse("accounts:donor_area"))
        self.assertContains(response, "Reserved by Cambridge Food Bank")

    def test_ac2_available_listing_past_its_deadline_shows_expired(self):
        listing = make_listing(self.donor, hours=-1)
        self.assertEqual(listing.display_status, "Expired")
        self.client.force_login(self.donor)
        response = self.client.get(reverse("accounts:donor_area"))
        self.assertContains(response, "Expired")

    def test_ac2_other_statuses_show_their_own_name(self):
        listing = make_listing(self.donor)
        self.assertEqual(listing.display_status, "Available")
        listing.reserve(self.charity)
        self.assertEqual(listing.display_status, "Reserved")

    def test_ac3_charity_sees_the_donor_of_its_reservation(self):
        make_listing(self.donor).reserve(self.charity)
        self.client.force_login(self.charity)
        response = self.client.get(reverse("accounts:charity_area"))
        self.assertContains(response, "Mill Road Greengrocer")


class EditAndWithdrawListingTests(TestCase):
    """US-10: a donor corrects or withdraws an available listing."""

    def setUp(self):
        self.donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        self.listing = make_listing(self.donor)
        self.edit_url = reverse("listings:edit", args=[self.listing.pk])
        self.withdraw_url = reverse(
            "listings:withdraw", args=[self.listing.pk]
        )
        self.client.force_login(self.donor)

    def test_ac1_donor_corrects_the_quantity(self):
        details = valid_listing(quantity="12")
        response = self.client.post(self.edit_url, details)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.quantity, Decimal("12"))
        self.assertRedirects(response, reverse("accounts:donor_area"))

    def test_ac2_edit_with_a_past_deadline_is_rejected(self):
        details = valid_listing(collection_deadline=deadline_in(hours=-1))
        response = self.client.post(self.edit_url, details)
        self.assertContains(response, "must be in the future")

    def test_ac3_withdrawn_listing_is_no_longer_available(self):
        self.client.post(self.withdraw_url)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.WITHDRAWN)
        self.assertNotIn(self.listing, Listing.objects.available())

    def test_ac4_donor_cannot_change_another_donors_listing(self):
        other = User.objects.create_user(
            username="bakery",
            email="team@bakery.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        self.client.force_login(other)
        self.assertEqual(self.client.get(self.edit_url).status_code, 404)
        self.assertEqual(self.client.post(self.withdraw_url).status_code, 404)

    def test_ac5_reserved_listing_cannot_be_changed(self):
        charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        self.listing.reserve(charity)
        self.assertEqual(self.client.get(self.edit_url).status_code, 404)
        self.assertEqual(self.client.post(self.withdraw_url).status_code, 404)


class UnresolvedCollectionsTests(TestCase):
    """US-12: admin view of overdue, unconfirmed reservations."""

    def setUp(self):
        self.url = reverse("listings:unresolved")
        self.admin = User.objects.create_user(
            username="staffadmin",
            email="admin@foodbridge.test",
            password="x-Strong-pass-1",
            role=User.Role.ADMIN,
        )
        self.donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role=User.Role.DONOR,
            organisation_name="Mill Road Greengrocer",
        )
        self.charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role=User.Role.CHARITY,
            organisation_name="Cambridge Food Bank",
        )
        self.client.force_login(self.admin)

    def make_overdue_reservation(self, postcode="CB1 2AB"):
        listing = make_listing(self.donor, postcode=postcode)
        listing.reserve(self.charity)
        Listing.objects.filter(pk=listing.pk).update(
            collection_deadline=timezone.now() - timedelta(hours=2)
        )
        listing.refresh_from_db()
        return listing

    def test_ac1_admin_sees_overdue_unconfirmed_reservations(self):
        overdue = self.make_overdue_reservation()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["listings"]), [overdue])

    def test_ac2_shows_donor_and_charity_names_and_emails(self):
        self.make_overdue_reservation()
        response = self.client.get(self.url)
        self.assertContains(response, "Mill Road Greengrocer")
        self.assertContains(response, "shop@greengrocer.test")
        self.assertContains(response, "Cambridge Food Bank")
        self.assertContains(response, "team@foodbank.test")

    def test_ac3_hides_collected_withdrawn_and_still_valid_listings(self):
        overdue = self.make_overdue_reservation(postcode="CB1 2AB")
        collected = self.make_overdue_reservation(postcode="CB2 1AA")
        collected.confirm_collected()
        withdrawn = make_listing(self.donor, postcode="CB3 1BB", hours=-2)
        withdrawn.withdraw()
        still_valid = make_listing(self.donor, postcode="CB4 1CC", hours=4)
        still_valid.reserve(self.charity)
        make_listing(self.donor, postcode="CB5 1DD", hours=4)
        make_listing(self.donor, postcode="CB6 1EE", hours=-2)
        response = self.client.get(self.url)
        self.assertEqual(list(response.context["listings"]), [overdue])

    def test_ac4_shows_not_collected_to_donor_and_charity(self):
        listing = self.make_overdue_reservation()
        self.assertEqual(listing.display_status, "Not collected")
        self.client.force_login(self.donor)
        donor_resp = self.client.get(reverse("accounts:donor_area"))
        self.assertContains(donor_resp, "Not collected")
        self.client.force_login(self.charity)
        charity_resp = self.client.get(reverse("accounts:charity_area"))
        self.assertContains(charity_resp, "Not collected")

    def test_ac5_only_admins_can_open_unresolved_collections(self):
        self.client.force_login(self.donor)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.charity)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.logout()
        anon_resp = self.client.get(self.url)
        self.assertEqual(anon_resp.status_code, 302)
        self.assertIn(reverse("accounts:login"), anon_resp.url)


class StaffDashboardTests(TestCase):
    """US-11: admin dashboard of active listings and scheduled collections."""

    def setUp(self):
        self.url = reverse("listings:dashboard")
        self.admin = User.objects.create_user(
            username="staffadmin",
            email="admin@foodbridge.test",
            password="x-Strong-pass-1",
            role=User.Role.ADMIN,
        )
        self.donor = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role=User.Role.DONOR,
            organisation_name="Mill Road Greengrocer",
        )
        self.charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role=User.Role.CHARITY,
            organisation_name="Cambridge Food Bank",
        )
        self.client.force_login(self.admin)

    def test_ac1_shows_active_available_and_reserved_listings_only(self):
        available = make_listing(self.donor, postcode="CB1 2AB", hours=5)
        reserved = make_listing(self.donor, postcode="CB2 1AA", hours=3)
        reserved.reserve(self.charity)
        make_listing(self.donor, postcode="CB3 1BB", hours=-2)  # expired
        collected = make_listing(self.donor, postcode="CB4 1CC", hours=4)
        collected.reserve(self.charity)
        collected.confirm_collected()
        withdrawn = make_listing(self.donor, postcode="CB5 1DD", hours=4)
        withdrawn.withdraw()

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["listings"]), [reserved, available]
        )
        self.assertContains(response, "Mill Road Greengrocer")
        self.assertContains(response, "Available")
        self.assertContains(response, "Reserved")
        self.assertNotContains(response, "CB3 1BB")
        self.assertNotContains(response, "CB4 1CC")
        self.assertNotContains(response, "CB5 1DD")

    def test_ac2_reserved_listings_show_charity_ordered_by_deadline(self):
        later = make_listing(self.donor, postcode="CB2 1AA", hours=8)
        later.reserve(self.charity)
        earlier = make_listing(self.donor, postcode="CB1 2AB", hours=2)
        earlier.reserve(self.charity)

        response = self.client.get(self.url)
        self.assertEqual(
            list(response.context["scheduled_collections"]),
            [earlier, later],
        )
        self.assertContains(response, "Cambridge Food Bank")
        body = response.content.decode()
        self.assertLess(body.index("CB1 2AB"), body.index("CB2 1AA"))

    def test_ac3_shows_counts_of_available_and_reserved_listings(self):
        make_listing(self.donor, postcode="CB1 2AB", hours=4)
        make_listing(self.donor, postcode="CB2 1AA", hours=6)
        reserved = make_listing(self.donor, postcode="CB3 1BB", hours=3)
        reserved.reserve(self.charity)
        make_listing(self.donor, postcode="CB4 1CC", hours=-2)  # expired

        response = self.client.get(self.url)
        self.assertEqual(response.context["available_count"], 2)
        self.assertEqual(response.context["reserved_count"], 1)
        self.assertContains(response, "Available: 2")
        self.assertContains(response, "Reserved: 1")

    def test_ac4_only_admins_can_open_dashboard(self):
        self.client.force_login(self.donor)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.charity)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.logout()
        anon_resp = self.client.get(self.url)
        self.assertEqual(anon_resp.status_code, 302)
        self.assertIn(reverse("accounts:login"), anon_resp.url)


class DonationReportTests(TestCase):
    """US-13: admin donation report totals and collected food per unit."""

    def setUp(self):
        self.url = reverse("listings:report")
        self.admin = User.objects.create_user(
            username="reportadmin",
            email="admin@foodbridge.test",
            password="x-Strong-pass-1",
            role=User.Role.ADMIN,
        )
        self.donor = User.objects.create_user(
            username="reportdonor",
            email="donor@foodbridge.test",
            password="x-Strong-pass-1",
            role=User.Role.DONOR,
            organisation_name="Mill Road Greengrocer",
        )
        self.charity = User.objects.create_user(
            username="reportcharity",
            email="charity@foodbridge.test",
            password="x-Strong-pass-1",
            role=User.Role.CHARITY,
            organisation_name="Cambridge Food Bank",
        )
        self.client.force_login(self.admin)

    def _make_with_unit(self, postcode, quantity, unit, hours=4):
        listing = make_listing(self.donor, postcode=postcode, hours=hours)
        listing.quantity = quantity
        listing.unit = unit
        listing.save()
        return listing

    def test_ac1_shows_listing_totals(self):
        make_listing(self.donor, postcode="CB1 2AB", hours=5)  # available
        active_res = make_listing(self.donor, postcode="CB2 1AA", hours=3)
        active_res.reserve(self.charity)
        collected = make_listing(self.donor, postcode="CB3 1BB", hours=4)
        collected.reserve(self.charity)
        collected.confirm_collected()
        withdrawn = make_listing(self.donor, postcode="CB4 1CC", hours=4)
        withdrawn.withdraw()
        not_collected = make_listing(self.donor, postcode="CB5 1DD", hours=4)
        not_collected.reserve(self.charity)
        Listing.objects.filter(pk=not_collected.pk).update(
            collection_deadline=(
                not_collected.collection_deadline - timedelta(hours=8)
            )
        )

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["created_count"], 5)
        self.assertEqual(response.context["collected_count"], 1)
        self.assertEqual(response.context["withdrawn_count"], 1)
        self.assertEqual(response.context["not_collected_count"], 1)
        self.assertContains(response, "Listings created: 5")
        self.assertContains(response, "Collected: 1")
        self.assertContains(response, "Withdrawn: 1")
        self.assertContains(response, "Not collected: 1")

    def test_ac2_collected_food_totalled_per_unit(self):
        kg1 = self._make_with_unit("CB1 2AB", 5, Listing.Unit.KG)
        kg1.reserve(self.charity)
        kg1.confirm_collected()
        kg2 = self._make_with_unit("CB1 2AC", 3, Listing.Unit.KG)
        kg2.reserve(self.charity)
        kg2.confirm_collected()
        items = self._make_with_unit("CB2 1AA", 10, Listing.Unit.ITEMS)
        items.reserve(self.charity)
        items.confirm_collected()
        portions = self._make_with_unit("CB3 1BB", 4, Listing.Unit.PORTIONS)
        portions.reserve(self.charity)
        portions.confirm_collected()

        # Non-collected listings must not be included in collected totals.
        self._make_with_unit("CB4 1CC", 9, Listing.Unit.KG)
        withdrawn = self._make_with_unit("CB5 1DD", 7, Listing.Unit.ITEMS)
        withdrawn.withdraw()

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "kg: 8")
        self.assertContains(response, "items: 10")
        self.assertContains(response, "portions: 4")

    def test_ac3_only_admins_can_open_report(self):
        self.client.force_login(self.donor)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.charity)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.logout()
        anon_resp = self.client.get(self.url)
        self.assertEqual(anon_resp.status_code, 302)
        self.assertIn(reverse("accounts:login"), anon_resp.url)
