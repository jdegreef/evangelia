from django.conf import settings


def editor_url(request):
    return {"evangelia_editor_url": settings.SITE_URL + "/editor/"}
