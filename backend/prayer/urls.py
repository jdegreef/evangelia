from django.urls import path

from . import views

urlpatterns = [
    path("", views.wall),
    path("<int:pk>/prayed/", views.prayed),
]
