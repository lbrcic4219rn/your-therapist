from django.test import TestCase

from therapists.models import Specialty, Therapist

from .helpers import make_therapist


class TherapistModelTests(TestCase):
    def test_str_is_full_name(self):
        therapist = make_therapist(first_name="Ana", last_name="Horvat")
        self.assertEqual(str(therapist), "Ana Horvat")

    def test_slug_is_made_from_name(self):
        therapist = make_therapist(first_name="Ivo", last_name="Kovač")
        self.assertEqual(therapist.slug, "ivo-kovac")

    def test_duplicate_names_get_numbered_slugs(self):
        first = make_therapist(first_name="Ana", last_name="Horvat")
        second = make_therapist(first_name="Ana", last_name="Horvat")
        third = make_therapist(first_name="Ana", last_name="Horvat")
        self.assertEqual([first.slug, second.slug, third.slug], ["ana-horvat", "ana-horvat-2", "ana-horvat-3"])

    def test_slug_does_not_change_when_name_changes(self):
        # Changing the slug would break links people have shared
        therapist = make_therapist(first_name="Ana", last_name="Horvat")
        therapist.last_name = "Kovač"
        therapist.save()
        self.assertEqual(therapist.slug, "ana-horvat")

    def test_absolute_url_uses_slug(self):
        therapist = make_therapist(first_name="Ana", last_name="Horvat")
        self.assertEqual(therapist.get_absolute_url(), "/therapists/ana-horvat/")

    def test_new_therapists_are_not_verified_by_default(self):
        # Safety rule: nobody is public until an admin verifies them
        therapist = Therapist.objects.create(
            first_name="New", last_name="Person", license_number="NEW-1", price_per_session=10
        )
        self.assertFalse(therapist.is_verified)


class SpecialtyModelTests(TestCase):
    def test_str_is_name(self):
        self.assertEqual(str(Specialty(name="Anxiety", slug="anxiety")), "Anxiety")
