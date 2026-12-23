# ---------------------------------------------------------------
# mixins.py
# Goal: only logged-in STAFF can open the Section 1 pages.
# Rule applied: role-based authorisation (non-functional requirement "Security").
# ---------------------------------------------------------------

# LoginRequiredMixin: sends the visitor to the login page if not logged in
# UserPassesTestMixin: lets us write our own test in test_func()
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

# We only READ from the account app (we never change it)
from accounts.models import User


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Use this mixin in every Section 1 view.
    Order matters: LoginRequiredMixin runs first, then our test."""

    # Roles allowed to use Section 1 (the student is NOT in this list)
    allowed_roles = [
        User.Role.ACCOMMODATION_OFFICER,
        User.Role.RESIDENCE_MANAGER,
        User.Role.FINANCE_OFFICER,
        User.Role.RECEPTION,
    ]

    def test_func(self):
        # self.request.user = the person who is logged in now
        user = self.request.user

        # Superuser (admin) can always enter.
        # Other users can enter only if their role is in the allowed list.
        # If this returns False, Django shows "403 Forbidden".
        return user.is_superuser or user.role in self.allowed_roles