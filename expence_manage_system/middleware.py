from django.conf import settings
from django.shortcuts import redirect


class LoginRequiredMiddleware:
    """
    Simple middleware that requires a user to be authenticated to view any page
    except those listed in EXEMPT_PATHS. This is a minimal, safe way to protect
    the existing app pages without changing view code.
    """

    EXEMPT_PATHS = [
        '/login/',
        '/logout/',
        '/admin/',
        '/static/',
        '/accounts/',
    ]

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        # Allow exempt paths and authenticated users
        if not request.user.is_authenticated:
            if not any(path.startswith(p) for p in self.EXEMPT_PATHS):
                login_url = settings.LOGIN_URL if hasattr(settings, 'LOGIN_URL') else '/login/'
                return redirect(f"{login_url}?next={path}")
        return self.get_response(request)
