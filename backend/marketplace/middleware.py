class TrustedOriginMiddleware:
    """When CSRF_TRUSTED_ORIGINS is *, mirror request Origin into META for CsrfViewMiddleware."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from django.conf import settings

        if not settings.CSRF_TRUSTED_ORIGINS and request.META.get("HTTP_ORIGIN"):
            request.META["CSRF_TRUSTED_ORIGINS"] = request.META["HTTP_ORIGIN"]
        return self.get_response(request)
