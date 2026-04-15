from functools import wraps
from django.shortcuts import redirect

def legacy_login_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.session.get("legacy_user_id"):
            return redirect("login")
        return view_func(request, *args, **kwargs)
    return wrapped

def role_required(*allowed_roles):
    allowed = {role.lower() for role in allowed_roles}

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            if not request.session.get("legacy_user_id"):
                return redirect("login")

            current_role = (request.session.get("legacy_role") or "").lower()
            if current_role not in allowed:
                return redirect("dashboard_home")

            return view_func(request, *args, **kwargs)
        return wrapped
    return decorator