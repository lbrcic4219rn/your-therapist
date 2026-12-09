from django.urls import path

from . import views

# Namespace, so templates can say {% url 'therapists:list' %} without name clashes
app_name = "therapists"

urlpatterns = [
    path("", views.therapist_list, name="list"),
    path("about/", views.therapist_about, name="about"),
    path("<slug:slug>/", views.therapist_detail, name="detail"),
]
