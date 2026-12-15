from django.urls import path

from . import views

urlpatterns = [
    path("ask/", views.ask),
    path("questions/", views.question_list),
    path("questions/<slug:slug>/", views.question_detail),
    path("studies/", views.study_list),
    path("studies/<slug:slug>/", views.study_detail),
    path("glossary/", views.glossary),
]
