"""List existing usernames that break the Latin-only rule (BUG-01)."""

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand

from accounts.models import LATIN_USERNAME_VALIDATOR, User


class Command(BaseCommand):
    help = "List usernames that use characters outside the Latin-only rule."

    def handle(self, *args, **options):
        invalid = []
        for user in User.objects.order_by("username"):
            try:
                LATIN_USERNAME_VALIDATOR(user.username)
            except ValidationError:
                invalid.append(user)

        if not invalid:
            self.stdout.write(
                self.style.SUCCESS("All usernames follow the Latin-only rule.")
            )
            return

        self.stdout.write(
            self.style.WARNING(
                f"{len(invalid)} username(s) break the Latin-only rule:"
            )
        )
        for user in invalid:
            self.stdout.write(f"- {user.username} (id {user.pk})")
