from io import StringIO

from django.core.management import CommandError, call_command
from django.test import TestCase

from therapists.models import Language, Specialty, Therapist

from .helpers import make_therapist


def seed(*args):
    """Run the command and return what it printed."""
    out = StringIO()
    call_command("seed_therapists", *args, stdout=out)
    return out.getvalue()


class SeedCommandTests(TestCase):
    def test_creates_requested_number(self):
        output = seed("--count", "10", "--seed", "1")
        self.assertEqual(Therapist.objects.count(), 10)
        self.assertIn("Created 10 therapists", output)

    def test_every_therapist_has_specialty_language_and_session_type(self):
        seed("--count", "20", "--seed", "1")
        for t in Therapist.objects.all():
            self.assertTrue(t.specialties.exists())
            self.assertTrue(t.languages.exists())
            self.assertTrue(t.offers_online or t.offers_in_person)

    def test_running_twice_adds_more_without_duplicating_lookups(self):
        seed("--count", "5")
        specialties, languages = Specialty.objects.count(), Language.objects.count()
        seed("--count", "5")
        self.assertEqual(Therapist.objects.count(), 10)
        self.assertEqual(Specialty.objects.count(), specialties)
        self.assertEqual(Language.objects.count(), languages)

    def test_clear_removes_only_seed_data(self):
        mine = make_therapist(first_name="Mine", license_number="REAL-1")
        seed("--count", "5")
        seed("--clear", "--count", "3")
        self.assertEqual(Therapist.objects.filter(license_number__startswith="SEED-").count(), 3)
        self.assertTrue(Therapist.objects.filter(pk=mine.pk).exists())

    def test_same_seed_gives_same_data(self):
        seed("--count", "5", "--seed", "42")
        first = list(Therapist.objects.order_by("license_number").values_list("first_name", "last_name", "city"))
        seed("--clear", "--count", "5", "--seed", "42")
        second = list(Therapist.objects.order_by("license_number").values_list("first_name", "last_name", "city"))
        self.assertEqual(first, second)

    def test_unverified_share(self):
        seed("--count", "10", "--unverified", "1")
        self.assertFalse(Therapist.objects.filter(is_verified=True).exists())
        seed("--clear", "--count", "10", "--unverified", "0")
        self.assertFalse(Therapist.objects.filter(is_verified=False).exists())

    def test_invalid_arguments(self):
        with self.assertRaises(CommandError):
            seed("--count", "-1")
        with self.assertRaises(CommandError):
            seed("--unverified", "2")

    def test_reuses_existing_specialty_with_same_slug(self):
        existing = Specialty.objects.create(name="Couples (my wording)", slug="couples-therapy")
        seed("--count", "3")
        self.assertEqual(Specialty.objects.filter(slug="couples-therapy").count(), 1)
        existing.refresh_from_db()
        self.assertEqual(existing.name, "Couples (my wording)")
