from django.urls import path

from . import views

urlpatterns = [
    path("courses/", views.course_list),
    path("courses/<slug:slug>/", views.course_detail),
    path("courses/<slug:slug>/progress/", views.course_progress),
    path("courses/<slug:slug>/lessons/<slug:lesson>/", views.lesson_detail),
    path("courses/<slug:slug>/lessons/<slug:lesson>/complete/", views.lesson_complete),
    path("courses/<slug:slug>/lessons/<slug:lesson>/check/", views.lesson_check),
    path("certificates/<str:code>/", views.certificate_detail),
    path("me/", views.my_learning),
    path("presentations/", views.presentation_list),
    path("presentations/<slug:slug>/", views.presentation_detail),
    path("presentations/<slug:slug>/download.pptx", views.presentation_pptx),
    path("plans/", views.plan_list),
    path("plans/<slug:slug>/", views.plan_detail),
    path("plans/<slug:slug>/progress/", views.plan_progress),
    path("plans/<slug:slug>/days/<int:day>/done/", views.plan_day_done),
]
