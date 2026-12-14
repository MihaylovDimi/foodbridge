"""Unit tests for the FoodBridge user model."""

from django.contrib.auth import get_user_model
from django.test import TestCase


class UserModelTests(TestCase):
    """The custom user model stores a role for each user."""

    def test_new_user_keeps_its_role(self):
        user = get_user_model().objects.create_user(
            username="greengrocer",
            password="a-strong-test-password",
            role="DONOR",
            organisation_name="Green Grocer Ltd",
        )
        self.assertEqual(user.role, "DONOR")
        self.assertEqual(user.organisation_name, "Green Grocer Ltd")

    def test_project_uses_the_custom_user_model(self):
        self.assertEqual(get_user_model()._meta.label, "accounts.User")
