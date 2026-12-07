from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied

def staff_permission_required(permission):

    def check_permission(user):
        if not user.is_authenticated:
            return False

        if not user.is_staff:
            raise PermissionDenied

        if not user.has_perm(permission):
            raise PermissionDenied(f"You do not have permission to access this resource.")

        return True

    return user_passes_test(check_permission)