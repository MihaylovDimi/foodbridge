"""Unit tests for FoodBridge user accounts."""

from django.contrib.auth import get_user_model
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
