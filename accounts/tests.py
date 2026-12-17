"""Unit tests for FoodBridge user accounts."""

from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

User = get_user_model()

VALID_DONOR = {
    "username": "greengrocer",
    "email": "shop@greengrocer.test",
    "organisation_name": "Green Grocer Ltd",
    "password1": "Surplus-food-2026",
    "password2": "Surplus-food-2026",
}


class UserModelTests(TestCase):
    """The custom user model stores a role for each user."""

    def test_new_user_keeps_its_role(self):
        user = User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="a-strong-test-password",
            role="DONOR",
            organisation_name="Green Grocer Ltd",
        )
        self.assertEqual(user.role, "DONOR")
        self.assertEqual(user.organisation_name, "Green Grocer Ltd")

    def test_project_uses_the_custom_user_model(self):
        self.assertEqual(User._meta.label, "accounts.User")


class DonorRegistrationTests(TestCase):
    """US-01: register and log in as a donor."""

    def setUp(self):
        self.url = reverse("accounts:register_donor")

    def test_ac1_valid_details_create_a_donor_and_log_them_in(self):
        response = self.client.post(self.url, VALID_DONOR)
        user = User.objects.get(username="greengrocer")
        self.assertEqual(user.role, "DONOR")
        self.assertRedirects(response, reverse("accounts:donor_area"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_ac2_empty_required_field_is_rejected(self):
        details = {**VALID_DONOR, "organisation_name": ""}
        response = self.client.post(self.url, details)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_ac2_invalid_email_is_rejected(self):
        details = {**VALID_DONOR, "email": "not-an-email"}
        self.client.post(self.url, details)
        self.assertFalse(User.objects.exists())

    def test_ac2_email_already_registered_is_rejected(self):
        User.objects.create_user(
            username="first",
            email="shop@greengrocer.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        details = {**VALID_DONOR, "email": "SHOP@greengrocer.test"}
        response = self.client.post(self.url, details)
        self.assertContains(response, "already exists")
        self.assertEqual(User.objects.count(), 1)

    def test_ac3_existing_donor_can_log_in(self):
        User.objects.create_user(
            username="greengrocer",
            email="shop@greengrocer.test",
            password="Surplus-food-2026",
            role="DONOR",
        )
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "greengrocer", "password": "Surplus-food-2026"},
            follow=True,
        )
        self.assertRedirects(response, reverse("accounts:donor_area"))
        self.assertContains(response, "Donor area")


class RoleAccessTests(TestCase):
    """US-01 AC4 and decision SD-06: each role sees only its own pages."""

    def setUp(self):
        self.donor = User.objects.create_user(
            username="donor",
            email="donor@test.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )

    def test_ac4_donor_is_refused_on_a_charity_page(self):
        self.client.force_login(self.donor)
        response = self.client.get(reverse("accounts:charity_area"))
        self.assertEqual(response.status_code, 403)

    def test_visitor_who_is_not_logged_in_is_sent_to_login(self):
        response = self.client.get(reverse("accounts:donor_area"))
        login_url = reverse("accounts:login")
        donor_url = reverse("accounts:donor_area")
        self.assertRedirects(response, f"{login_url}?next={donor_url}")


class LatinUsernameTests(TestCase):
    """BUG-01: usernames may only use Latin letters, numbers and @/./+/-/_."""

    def register(self, username):
        details = {**VALID_DONOR, "username": username}
        return self.client.post(reverse("accounts:register_donor"), details)

    def test_ac1_username_with_a_cyrillic_letter_is_rejected(self):
        # "N\u0435wTest" looks like "NewTest" but uses a Cyrillic "е".
        self.register("N\u0435wTest")
        self.assertFalse(User.objects.exists())

    def test_ac1_fully_cyrillic_username_is_rejected(self):
        self.register("\u041f\u0435\u0442\u044a\u0440")  # "Петър"
        self.assertFalse(User.objects.exists())

    def test_ac2_latin_username_with_allowed_symbols_is_accepted(self):
        self.register("green.grocer_1")
        exists = User.objects.filter(username="green.grocer_1").exists()
        self.assertTrue(exists)

    def test_ac4_invalid_username_shows_a_clear_message(self):
        response = self.register("N\u0435wTest")
        self.assertContains(response, "Use only Latin letters")


class CheckUsernamesCommandTests(TestCase):
    """BUG-01 AC3: existing accounts can be checked for unsafe usernames."""

    def run_command(self):
        output = StringIO()
        call_command("check_usernames", stdout=output)
        return output.getvalue()

    def test_reports_when_all_usernames_are_latin(self):
        User.objects.create_user(
            username="greengrocer",
            email="a@a.test",
            password="x",
            role="DONOR",
        )
        self.assertIn("All usernames follow", self.run_command())

    def test_lists_a_username_created_before_the_rule(self):
        # bulk_create skips validation, like an account made before BUG-01.
        User.objects.bulk_create(
            [User(username="N\u0435wTest", email="b@b.test", role="DONOR")]
        )
        output = self.run_command()
        self.assertIn("1 username(s) break the Latin-only rule", output)
        self.assertIn("N\u0435wTest", output)


VALID_CHARITY = {
    "username": "foodbank",
    "email": "team@foodbank.test",
    "organisation_name": "Cambridge Food Bank",
    "password1": "Surplus-food-2026",
    "password2": "Surplus-food-2026",
}


class CharityRegistrationTests(TestCase):
    """US-02: register and log in as a charity."""

    def setUp(self):
        self.url = reverse("accounts:register_charity")

    def test_ac1_valid_details_create_a_charity_and_log_them_in(self):
        response = self.client.post(self.url, VALID_CHARITY)
        user = User.objects.get(username="foodbank")
        self.assertEqual(user.role, "CHARITY")
        self.assertRedirects(response, reverse("accounts:charity_area"))

    def test_ac2_empty_required_field_is_rejected(self):
        details = {**VALID_CHARITY, "email": ""}
        self.client.post(self.url, details)
        self.assertFalse(User.objects.exists())

    def test_ac2_invalid_email_is_rejected(self):
        details = {**VALID_CHARITY, "email": "not-an-email"}
        self.client.post(self.url, details)
        self.assertFalse(User.objects.exists())

    def test_ac2_email_already_registered_is_rejected(self):
        User.objects.create_user(
            username="donor",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="DONOR",
        )
        response = self.client.post(self.url, VALID_CHARITY)
        self.assertContains(response, "already exists")
        self.assertEqual(User.objects.count(), 1)

    def test_ac3_existing_charity_can_log_in(self):
        User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="Surplus-food-2026",
            role="CHARITY",
        )
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "foodbank", "password": "Surplus-food-2026"},
            follow=True,
        )
        self.assertRedirects(response, reverse("accounts:charity_area"))
        self.assertContains(response, "Charity area")

    def test_ac4_charity_is_refused_on_a_donor_page(self):
        charity = User.objects.create_user(
            username="foodbank",
            email="team@foodbank.test",
            password="x-Strong-pass-1",
            role="CHARITY",
        )
        self.client.force_login(charity)
        response = self.client.get(reverse("accounts:donor_area"))
        self.assertEqual(response.status_code, 403)
