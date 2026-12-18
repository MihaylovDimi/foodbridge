"""Admin pages for food listings."""

from django.contrib import admin

from .models import Listing


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = (
        "category",
        "quantity",
        "unit",
        "postcode",
        "collection_deadline",
        "status",
        "donor",
    )
    list_filter = ("status", "category")
