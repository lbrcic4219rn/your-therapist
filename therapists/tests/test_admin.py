from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from therapists.models import Therapist

from .helpers import make_therapist

CHANGELIST_URL = reverse("admin:therapists_therapist_changelist")


class TherapistAdminTests(TestCase):
    def setUp(self):
        admin = User.objects.create_superuser("admin", "admin@example.com", "test-password")
        self.client.force_login(admin)  # log in without going through the login form

    def run_action(self, action, therapists):
        return self.client.post(
            CHANGELIST_URL,
            {"action": action, "_selected_action": [t.pk for t in therapists]},
            follow=True,
        )

    def test_list_and_edit_pages_load(self):
        therapist = make_therapist()
        self.assertEqual(self.client.get(CHANGELIST_URL).status_code, 200)
        change_url = reverse("admin:therapists_therapist_change", args=[therapist.pk])
        self.assertEqual(self.client.get(change_url).status_code, 200)

    def test_mark_verified_action(self):
        a, b = make_therapist(is_verified=False), make_therapist(is_verified=False)
        response = self.run_action("mark_verified", [a, b])
        self.assertContains(response, "2 therapist(s) marked as verified.")
        self.assertEqual(Therapist.objects.filter(is_verified=True).count(), 2)

    def test_mark_unverified_action(self):
        therapist = make_therapist(is_verified=True)
        self.run_action("mark_unverified", [therapist])
        therapist.refresh_from_db()
        self.assertFalse(therapist.is_verified)

    def test_mark_online_action(self):
        therapist = make_therapist(offers_online=False)
        self.run_action("mark_online", [therapist])
        therapist.refresh_from_db()
        self.assertTrue(therapist.offers_online)

    def test_admin_requires_login(self):
        self.client.logout()
        response = self.client.get(CHANGELIST_URL)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response["Location"])
