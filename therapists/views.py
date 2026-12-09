from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .forms import TherapistFilterForm
from .models import Therapist

PAGE_SIZE = 9


def verified_therapists():
    """The only therapists the public may see. Every public view starts here."""
    return Therapist.objects.filter(is_verified=True).prefetch_related("specialties", "languages")


def filter_therapists(therapists, data):
    """Narrow a queryset using the cleaned data of TherapistFilterForm."""
    if q := data.get("q"):
        # Q objects let us OR conditions together: match any of these fields
        therapists = therapists.filter(
            Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(title__icontains=q)
            | Q(bio__icontains=q)
            | Q(specialties__name__icontains=q)
        )
    if data.get("specialty"):
        therapists = therapists.filter(specialties=data["specialty"])
    if data.get("language"):
        therapists = therapists.filter(languages=data["language"])
    if city := data.get("city"):
        therapists = therapists.filter(city__iexact=city.strip())
    if data.get("max_price") is not None:
        therapists = therapists.filter(price_per_session__lte=data["max_price"])
    if data.get("online"):
        therapists = therapists.filter(offers_online=True)
    if data.get("in_person"):
        therapists = therapists.filter(offers_in_person=True)
    # Joining through many-to-many tables can return the same therapist twice
    return therapists.distinct()


def therapist_list(request):
    form = TherapistFilterForm(request.GET or None)
    therapists = verified_therapists()
    if form.is_valid():
        therapists = filter_therapists(therapists, form.cleaned_data)

    page = Paginator(therapists, PAGE_SIZE).get_page(request.GET.get("page"))

    # Current filters without "page", so pagination links keep the filters
    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "therapists/therapist_list.html", {
        "form": form,
        "page": page,
        "therapists": page.object_list,
        "filter_query": params.urlencode(),
        "is_filtered": bool(params),
    })


def therapist_about(request):
    return render(request, "therapists/about.html")


def therapist_detail(request, slug):
    # Unverified (or non-existent) slug -> 404, so unverified profiles stay hidden
    therapist = get_object_or_404(verified_therapists(), slug=slug)
    return render(request, "therapists/therapist_detail.html", {"therapist": therapist})
