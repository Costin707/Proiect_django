from django.conf import settings

def info_firma(request):
    return {
        "firma": settings.DATE_FIRMA,
        "ip_utilizator": getattr(request, "ip", request.META.get("REMOTE_ADDR", "127.0.0.1")),
    }