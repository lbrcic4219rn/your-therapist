from django.db.models import Q
from django.views.generic import DetailView, ListView, TemplateView

from .forms import TherapistFilterForm
from .models import Therapist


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


class TherapistListView(ListView):
    """Public list of verified therapists, with filters and pagination.

    ListView already knows how to: get a queryset, paginate it, pick a template
    and render it. We only override the parts that are specific to us.
    """

    template_name = "therapists/therapist_list.html"
    context_object_name = "therapists"  # name of the list in the template
    paginate_by = 9

    def get_queryset(self):
        # Called by ListView to get the objects to show
        self.form = TherapistFilterForm(self.request.GET or None)
        therapists = verified_therapists()
        if self.form.is_valid():
            therapists = filter_therapists(therapists, self.form.cleaned_data)
        return therapists

    def paginate_queryset(self, queryset, page_size):
        # ListView's default returns 404 for ?page=99 or ?page=abc.
        # Paginator.get_page() is forgiving instead (last/first page), as before.
        paginator = self.get_paginator(queryset, page_size)
        page = paginator.get_page(self.request.GET.get(self.page_kwarg))
        return paginator, page, page.object_list, page.has_other_pages()

    def get_context_data(self, **kwargs):
        # Add our own variables to what ListView already provides
        # (therapists, page_obj, paginator, is_paginated)
        context = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop("page", None)
        context["form"] = self.form
        context["filter_query"] = params.urlencode()
        context["is_filtered"] = bool(params)
        return context


class TherapistDetailView(DetailView):
    """One therapist's profile. Unverified or unknown slugs give a 404."""

    template_name = "therapists/therapist_detail.html"
    context_object_name = "therapist"
    # DetailView looks the object up by the <slug:slug> URL part inside this queryset,
    # so unverified therapists can never be found here.

    def get_queryset(self):
        return verified_therapists()


class AboutView(TemplateView):
    template_name = "therapists/about.html"
