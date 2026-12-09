"""Fill the local database with fake therapists for development.

    python manage.py seed_therapists              # 30 therapists
    python manage.py seed_therapists --count 100
    python manage.py seed_therapists --clear      # remove earlier seed data first
    python manage.py seed_therapists --seed 42    # same "random" data every time

Seeded therapists have licence numbers starting with SEED-, so --clear only
removes them and never touches therapists you added yourself.
"""

import random
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from therapists.models import Language, Specialty, Therapist

SEED_PREFIX = "SEED-"

FIRST_NAMES = [
    "Ana", "Ivana", "Marija", "Petra", "Lucija", "Maja", "Jelena", "Sara", "Nina", "Tea",
    "Ivan", "Marko", "Luka", "Petar", "Josip", "Nikola", "Filip", "Matej", "Tomislav", "Stefan",
]
LAST_NAMES = [
    "Horvat", "Kovačević", "Babić", "Marić", "Jurić", "Novak", "Knežević", "Petrović",
    "Jovanović", "Nikolić", "Popović", "Đorđević", "Vuković", "Tomić", "Pavlović", "Šarić",
]
CITIES = ["Zagreb", "Split", "Rijeka", "Osijek", "Beograd", "Novi Sad", "Ljubljana", "Sarajevo"]
SPECIALTIES = [
    "Anxiety", "Depression", "Couples therapy", "Trauma and PTSD", "Grief and loss",
    "Addiction", "Eating disorders", "Stress and burnout", "Family therapy", "Child and adolescent",
]
LANGUAGES = ["Croatian", "Serbian", "English", "German", "Slovenian", "Italian"]
TITLES = [
    "Clinical psychologist", "Psychotherapist", "CBT therapist", "Gestalt therapist",
    "Family and couples therapist", "Psychiatrist", "Counselling psychologist",
]
BIO_SENTENCES = [
    "I work with adults who feel stuck and want practical tools for change.",
    "My approach is warm, direct and based on evidence.",
    "Together we will look at patterns in your thoughts, feelings and relationships.",
    "I have more than ten years of experience in private practice and clinics.",
    "Sessions are a safe, confidential space to talk about anything.",
    "I combine cognitive behavioural therapy with mindfulness techniques.",
    "Many of my clients come to me during big life changes.",
    "I believe therapy works best when it is a real partnership.",
]


class Command(BaseCommand):
    help = "Create fake therapists (plus specialties and languages) for local development."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=30, help="How many therapists to create (default 30).")
        parser.add_argument("--clear", action="store_true", help="Delete earlier seed therapists first.")
        parser.add_argument("--seed", type=int, help="Random seed, for the same data every run.")
        parser.add_argument("--unverified", type=float, default=0.2,
                            help="Share of therapists left unverified, 0-1 (default 0.2).")

    @transaction.atomic  # all or nothing: an error halfway leaves the database unchanged
    def handle(self, *args, count, clear, seed, unverified, **options):
        if count < 0:
            raise CommandError("--count must be 0 or more.")
        if not 0 <= unverified <= 1:
            raise CommandError("--unverified must be between 0 and 1.")

        rng = random.Random(seed)

        if clear:
            deleted, _ = Therapist.objects.filter(license_number__startswith=SEED_PREFIX).delete()
            self.stdout.write(f"Deleted {deleted} earlier seed rows.")

        # get_or_create: reuse what already exists, so running twice doesn't duplicate these
        specialties = [
            Specialty.objects.get_or_create(slug=slugify(name), defaults={"name": name})[0]
            for name in SPECIALTIES
        ]
        languages = [Language.objects.get_or_create(name=name)[0] for name in LANGUAGES]

        # Continue after the highest existing SEED- number, so licence numbers stay unique
        existing = Therapist.objects.filter(license_number__startswith=SEED_PREFIX).values_list("license_number", flat=True)
        next_number = max((int(n.removeprefix(SEED_PREFIX)) for n in existing), default=0) + 1
        for i in range(count):
            offers_online = rng.random() < 0.8
            therapist = Therapist.objects.create(
                first_name=rng.choice(FIRST_NAMES),
                last_name=rng.choice(LAST_NAMES),
                title=rng.choice(TITLES),
                bio=" ".join(rng.sample(BIO_SENTENCES, k=rng.randint(2, 4))),
                license_number=f"{SEED_PREFIX}{next_number + i:05d}",
                is_verified=rng.random() >= unverified,
                city=rng.choice(CITIES),
                offers_online=offers_online,
                # everyone offers at least one kind of session
                offers_in_person=(not offers_online) or rng.random() < 0.5,
                price_per_session=Decimal(rng.randrange(30, 121, 5)),
            )
            therapist.specialties.set(rng.sample(specialties, k=rng.randint(1, 3)))
            therapist.languages.set(rng.sample(languages, k=rng.randint(1, 3)))

        verified = Therapist.objects.filter(license_number__startswith=SEED_PREFIX, is_verified=True).count()
        total = Therapist.objects.filter(license_number__startswith=SEED_PREFIX).count()
        self.stdout.write(self.style.SUCCESS(
            f"Created {count} therapists. Seed data now: {total} therapists, {verified} verified."
        ))
