from django.urls import path

from . import views

urlpatterns = [
    path("topics/", views.topic_list),
    path("topics/<slug:slug>/", views.topic_detail),
    # Before the <slug> routes, which would otherwise take these words.
    path("testimonies/featured/", views.featured_testimony),
    path("testimonies/submit/", views.submit_testimony),
    path("testimonies/<slug:slug>/responses/", views.testimony_responses),
    path("testimony-collections/", views.collection_list),
    path("testimony-collections/<slug:slug>/", views.collection_detail),
]
for kind in views.KINDS:
    urlpatterns += [
        path(f"{kind}/", views.entry_list, {"kind": kind}),
        path(f"{kind}/<slug:slug>/", views.entry_detail, {"kind": kind}),
    ]
