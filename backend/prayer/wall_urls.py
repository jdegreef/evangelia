"""The prayer wall's API, mounted only by its tests.

The wall is switched off on the site for now, so config/urls.py leaves
prayer.urls out; to bring it back, add this line there again.
"""

from django.urls import include, path

urlpatterns = [path("api/prayer/", include("prayer.urls"))]
