"""Top-level URLs for the FoodBridge project."""

from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="accounts:home")),
    path("accounts/", include("accounts.urls")),
    path("listings/", include("listings.urls")),
    path("admin/", admin.site.urls),
]
