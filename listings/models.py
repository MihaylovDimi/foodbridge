"""Models for food listings."""

from django.conf import settings
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone

# A simple check of the UK postcode shape, for example "CB1 2AB".
UK_POSTCODE_VALIDATOR = RegexValidator(
    regex=r"^[A-Z]{1,2}[0-9][A-Z0-9]? ?[0-9][A-Z]{2}$",
    message="Enter a valid UK postcode, for example CB1 2AB.",
)


class ListingQuerySet(models.QuerySet):
    def available(self):
        """Decision SD-10: status Available and the deadline not passed."""
        return self.filter(
            status=Listing.Status.AVAILABLE,
            collection_deadline__gt=timezone.now(),
        )

    def unresolved(self):
        """US-12: reserved listings whose collection deadline has passed."""
        return self.filter(
            status=Listing.Status.RESERVED,
            collection_deadline__lte=timezone.now(),
        )

    def active(self):
        """US-11: available (not expired) and reserved listings."""
        available = models.Q(
            status=Listing.Status.AVAILABLE,
            collection_deadline__gt=timezone.now(),
        )
        reserved = models.Q(status=Listing.Status.RESERVED)
        return self.filter(available | reserved).order_by(
            "collection_deadline"
        )

    def collected_totals_by_unit(self):
        """US-13: total collected food quantity grouped by unit."""
        rows = (
            self.filter(status=Listing.Status.COLLECTED)
            .values("unit")
            .annotate(total=models.Sum("quantity"))
        )
        totals = {row["unit"]: row["total"] or 0 for row in rows}
        return [
            ("kg", totals.get(Listing.Unit.KG, 0)),
            ("items", totals.get(Listing.Unit.ITEMS, 0)),
            ("portions", totals.get(Listing.Unit.PORTIONS, 0)),
        ]


class Listing(models.Model):
    """Surplus food that a donor offers for collection."""

    class Category(models.TextChoices):
        # Decision SD-09: a fixed list of six categories.
        BAKERY = "BAKERY", "Bakery"
        FRUIT_VEG = "FRUIT_VEG", "Fruit and vegetables"
        DAIRY = "DAIRY", "Dairy"
        MEAT_FISH = "MEAT_FISH", "Meat and fish"
        READY_MEALS = "READY_MEALS", "Ready meals"
        OTHER = "OTHER", "Other"

    class Unit(models.TextChoices):
        # Decision SD-08: a quantity always has a unit.
        KG = "KG", "kg"
        ITEMS = "ITEMS", "items"
        PORTIONS = "PORTIONS", "portions"

    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        RESERVED = "RESERVED", "Reserved"
        COLLECTED = "COLLECTED", "Collected"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"

    donor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="listings",
    )
    category = models.CharField(max_length=20, choices=Category.choices)
    description = models.CharField(max_length=200, blank=True)
    quantity = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    unit = models.CharField(max_length=10, choices=Unit.choices)
    # Decision SD-07: postcode and address.
    postcode = models.CharField(
        max_length=8, validators=[UK_POSTCODE_VALIDATOR]
    )
    address = models.CharField(max_length=255)
    collection_deadline = models.DateTimeField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.AVAILABLE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    # US-05: which charity reserved the listing, and when.
    reserved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reservations",
    )
    reserved_at = models.DateTimeField(null=True, blank=True)

    objects = ListingQuerySet.as_manager()

    class Meta:
        ordering = ["collection_deadline"]

    @property
    def display_status(self):
        """US-09 and US-12: show Expired or Not collected after deadline."""
        expired = self.collection_deadline <= timezone.now()
        if self.status == self.Status.AVAILABLE and expired:
            return "Expired"
        if self.status == self.Status.RESERVED and expired:
            return "Not collected"
        return self.get_status_display()

    def reserve(self, charity):
        """US-05 and US-06: reserve this listing for the charity.

        Decision SD-12: one database update that only succeeds while the
        listing is still available, so two charities can never both
        reserve it. Returns True if this charity got the reservation.
        """
        updated = Listing.objects.available().filter(pk=self.pk).update(
            status=self.Status.RESERVED,
            reserved_by=charity,
            reserved_at=timezone.now(),
        )
        self.refresh_from_db()
        return updated == 1

    def cancel_reservation(self):
        """US-07: the charity cancels; the listing is offered again.

        If the deadline has passed, available() still hides it (SD-10).
        """
        self.status = self.Status.AVAILABLE
        self.reserved_by = None
        self.reserved_at = None
        self.save()

    def confirm_collected(self):
        """US-08: the donor confirms the charity collected the food."""
        self.status = self.Status.COLLECTED
        self.save()

    def withdraw(self):
        """US-10: the donor withdraws food that is no longer available."""
        self.status = self.Status.WITHDRAWN
        self.save()

    def __str__(self):
        return (
            f"{self.get_category_display()}: {self.quantity:g} "
            f"{self.get_unit_display()} ({self.postcode})"
        )
