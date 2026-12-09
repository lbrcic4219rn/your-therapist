from django.test import TestCase
from django.urls import reverse

from therapists.models import Language, Specialty

from .helpers import make_therapist

LIST_URL = reverse("therapists:list")


class TherapistListTests(TestCase):
    def test_shows_only_verified_therapists(self):
        make_therapist(first_name="Visible", is_verified=True)
        make_therapist(first_name="Hidden", is_verified=False)

        response = self.client.get(LIST_URL)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "therapists/therapist_list.html")
        self.assertContains(response, "Visible")
        self.assertNotContains(response, "Hidden")

    def test_empty_list_message(self):
        response = self.client.get(LIST_URL)
        self.assertContains(response, "No therapists yet")

    def test_home_redirects_to_list(self):
        response = self.client.get("/")
        self.assertRedirects(response, LIST_URL)

    def test_query_count_does_not_grow_with_therapists(self):
        # prefetch_related keeps this constant (no N+1 queries)
        anxiety = Specialty.objects.create(name="Anxiety", slug="anxiety")
        for i in range(5):
            make_therapist(last_name=f"T{i}").specialties.add(anxiety)
        with self.assertNumQueries(6):
            self.client.get(LIST_URL)


class TherapistFilterTests(TestCase):
    """One small, known data set; each test checks one filter."""

    @classmethod
    def setUpTestData(cls):
        # Runs once for the whole class (faster than setUp, which runs per test)
        cls.anxiety = Specialty.objects.create(name="Anxiety", slug="anxiety")
        cls.couples = Specialty.objects.create(name="Couples therapy", slug="couples-therapy")
        cls.croatian = Language.objects.create(name="Croatian")

        cls.ana = make_therapist(first_name="Ana", last_name="Horvat", city="Zagreb",
                                 price_per_session=40, offers_online=True, offers_in_person=False)
        cls.ana.specialties.add(cls.anxiety)
        cls.ana.languages.add(cls.croatian)

        cls.ivo = make_therapist(first_name="Ivo", last_name="Kovac", city="Split",
                                 price_per_session=80, offers_online=False, offers_in_person=True)
        cls.ivo.specialties.add(cls.anxiety, cls.couples)

        cls.hidden = make_therapist(first_name="Hidden", city="Zagreb", price_per_session=10, is_verified=False)
        cls.hidden.specialties.add(cls.anxiety)

    def names(self, **params):
        """Names of the therapists shown for these GET parameters."""
        response = self.client.get(LIST_URL, params)
        self.assertEqual(response.status_code, 200)
        return sorted(t.first_name for t in response.context["therapists"])

    def test_no_filters(self):
        self.assertEqual(self.names(), ["Ana", "Ivo"])

    def test_specialty(self):
        self.assertEqual(self.names(specialty="couples-therapy"), ["Ivo"])

    def test_specialty_shared_by_both_is_not_duplicated(self):
        self.assertEqual(self.names(specialty="anxiety"), ["Ana", "Ivo"])

    def test_language(self):
        self.assertEqual(self.names(language=self.croatian.pk), ["Ana"])

    def test_city_is_case_insensitive(self):
        self.assertEqual(self.names(city="zagreb"), ["Ana"])

    def test_max_price(self):
        self.assertEqual(self.names(max_price=50), ["Ana"])

    def test_online_and_in_person(self):
        self.assertEqual(self.names(online="on"), ["Ana"])
        self.assertEqual(self.names(in_person="on"), ["Ivo"])

    def test_search_matches_name_and_specialty(self):
        self.assertEqual(self.names(q="horv"), ["Ana"])
        self.assertEqual(self.names(q="couples"), ["Ivo"])

    def test_search_never_finds_unverified(self):
        self.assertEqual(self.names(q="hidden"), [])

    def test_combined_filters(self):
        self.assertEqual(self.names(specialty="anxiety", city="Split"), ["Ivo"])

    def test_invalid_input_shows_error_and_does_not_filter(self):
        response = self.client.get(LIST_URL, {"max_price": "abc", "city": "Split"})
        self.assertContains(response, "Enter a number.")
        self.assertEqual(len(response.context["therapists"]), 2)


class PaginationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for i in range(12):
            make_therapist(last_name=f"P{i:02}", city="Zagreb" if i < 10 else "Split")

    def test_first_page_has_nine(self):
        response = self.client.get(LIST_URL)
        self.assertEqual(len(response.context["therapists"]), 9)
        self.assertContains(response, "Page 1 of 2")

    def test_second_page_has_rest(self):
        response = self.client.get(LIST_URL, {"page": 2})
        self.assertEqual(len(response.context["therapists"]), 3)

    def test_bad_page_numbers_do_not_404(self):
        self.assertContains(self.client.get(LIST_URL, {"page": 99}), "Page 2 of 2")
        self.assertContains(self.client.get(LIST_URL, {"page": "abc"}), "Page 1 of 2")

    def test_page_links_keep_filters(self):
        response = self.client.get(LIST_URL, {"city": "Zagreb"})
        self.assertContains(response, "?city=Zagreb&amp;page=2")


class TherapistDetailTests(TestCase):
    def test_verified_profile_is_shown(self):
        therapist = make_therapist(first_name="Ana", last_name="Horvat", bio="I help with anxiety.")
        response = self.client.get(therapist.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ana Horvat")
        self.assertContains(response, "I help with anxiety.")

    def test_unverified_profile_is_404(self):
        therapist = make_therapist(is_verified=False)
        response = self.client.get(therapist.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_unknown_slug_is_404(self):
        response = self.client.get(reverse("therapists:detail", args=["nobody"]))
        self.assertEqual(response.status_code, 404)

    def test_bio_html_is_escaped(self):
        therapist = make_therapist(bio="<script>alert(1)</script>")
        response = self.client.get(therapist.get_absolute_url())
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertContains(response, "&lt;script&gt;")


class AboutPageTests(TestCase):
    def test_about_page(self):
        response = self.client.get(reverse("therapists:about"))
        self.assertContains(response, "About Your Therapist")
