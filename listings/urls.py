"""URLs for food listings."""

from django.urls import path

from . import views

app_name = "listings"

urlpatterns = [
    path("new/", views.create_listing, name="create"),
    path("available/", views.available_listings, name="available"),
    path("<int:pk>/reserve/", views.reserve_listing, name="reserve"),
    path("<int:pk>/cancel/", views.cancel_reservation, name="cancel"),
    path("<int:pk>/confirm/", views.confirm_collection, name="confirm"),
    path("<int:pk>/edit/", views.edit_listing, name="edit"),
    path("<int:pk>/withdraw/", views.withdraw_listing, name="withdraw"),
    path("unresolved/", views.unresolved_collections, name="unresolved"),
    path("dashboard/", views.staff_dashboard, name="dashboard"),
    path("report/", views.donation_report, name="report"),
]
