"""Access control for pages that belong to one role only."""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(role):
    """Allow a view only for logged-in users with the given role.

    Anonymous users are sent to the login page. Logged-in users with a
    different role get "403 Forbidden" (decision SD-06).
    """

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role != role:
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapper

    return decorator
