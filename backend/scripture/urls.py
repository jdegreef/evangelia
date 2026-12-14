from django.urls import path

from . import views

urlpatterns = [path("passage/", views.passage)]
