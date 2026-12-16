"""Views for registration and the role areas."""

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .decorators import role_required
from .forms import RegistrationForm
from .models import User

AREA_FOR_ROLE = {
    User.Role.DONOR: "accounts:donor_area",
    User.Role.CHARITY: "accounts:charity_area",
}


def register(request, role):
    """Register a new user with the role given by the URL."""
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.role = role
        user.save()
        login(request, user)
        return redirect(AREA_FOR_ROLE[role])
    role_label = User.Role(role).label
    return render(
        request,
        "accounts/register.html",
        {"form": form, "role_label": role_label},
    )


@login_required
def home(request):
    """Send a logged-in user to the area for their role."""
    area = AREA_FOR_ROLE.get(request.user.role)
    if area is None:
        return redirect("admin:index")
    return redirect(area)


@role_required(User.Role.DONOR)
def donor_area(request):
    return render(request, "accounts/donor_area.html")


@role_required(User.Role.CHARITY)
def charity_area(request):
    return render(request, "accounts/charity_area.html")
