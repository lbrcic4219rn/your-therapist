from django.shortcuts import get_object_or_404, render

from .models import Therapist


def verified_therapists():
    """The only therapists the public may see. Every public view starts here."""
    return Therapist.objects.filter(is_verified=True).prefetch_related("specialties", "languages")


def therapist_list(request):
    therapists = verified_therapists()
    return render(request, "therapists/therapist_list.html", {"therapists": therapists})


def therapist_about(request):
    return render(request, "therapists/about.html")


def therapist_detail(request, slug):
    # Unverified (or non-existent) slug -> 404, so unverified profiles stay hidden
    therapist = get_object_or_404(verified_therapists(), slug=slug)
    return render(request, "therapists/therapist_detail.html", {"therapist": therapist})
