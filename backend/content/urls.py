from django.urls import path

from . import views

urlpatterns = [
    path("topics/", views.topic_list),
    path("topics/<slug:slug>/", views.topic_detail),
]
for kind in views.KINDS:
    urlpatterns += [
        path(f"{kind}/", views.entry_list, {"kind": kind}),
        path(f"{kind}/<slug:slug>/", views.entry_detail, {"kind": kind}),
    ]
