"""URLs for user accounts."""

from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .models import User

app_name = "accounts"

urlpatterns = [
    path(
        "register/donor/",
        views.register,
        {"role": User.Role.DONOR},
        name="register_donor",
    ),
    path(
        "register/charity/",
        views.register,
        {"role": User.Role.CHARITY},
        name="register_charity",
    ),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("home/", views.home, name="home"),
    path("donor/", views.donor_area, name="donor_area"),
    path("charity/", views.charity_area, name="charity_area"),
]
