from django.urls import path

from . import views

urlpatterns = [
    path("", views.site_search),
    path("sitemap/", views.sitemap),
    path("catalog/", views.catalog),
]
