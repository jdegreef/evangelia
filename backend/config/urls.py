from django.contrib import admin
from django.urls import include, path

from common.views import health
from editorial.views import admin_sign_in

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health),
    path("api/me/", include("accounts.urls")),
    path("api/content/", include("content.urls")),
    path("api/apologetics/", include("apologetics.urls")),
    path("api/scripture/", include("scripture.urls")),
    path("api/search/", include("search.urls")),
    path("api/newsletter/", include("newsletter.urls")),
    path("api/share/", include("share.urls")),
    path("api/learn/", include("learn.urls")),
    path("api/feedback/", include("feedback.urls")),
    path("api/connect/", include("connect.urls")),
    path("api/ask/", include("ask.urls")),
    path("api/editorial/sign-in/", admin_sign_in),
]
