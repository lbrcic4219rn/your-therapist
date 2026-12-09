from django.urls import path

from . import views

# Namespace, so templates can say {% url 'therapists:list' %} without name clashes
app_name = "therapists"

urlpatterns = [
    # Class-based views are turned into a view function with .as_view()
    path("", views.TherapistListView.as_view(), name="list"),
    path("about/", views.AboutView.as_view(), name="about"),
    path("<slug:slug>/", views.TherapistDetailView.as_view(), name="detail"),
]
