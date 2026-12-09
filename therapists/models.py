from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Specialty(models.Model):
    """An area a therapist works in, e.g. "Anxiety", "Couples therapy"."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "specialties"

    def __str__(self):
        return self.name


class Language(models.Model):
    """A language a therapist can hold sessions in."""

    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Therapist(models.Model):
    """A therapist profile. Only verified therapists are shown to the public."""

    # Who they are
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    title = models.CharField(
        max_length=150, blank=True, help_text='e.g. "Clinical psychologist, CBT therapist"'
    )
    bio = models.TextField(blank=True)
    photo_url = models.URLField(blank=True)

    # Registration: checked by an admin before the profile goes public
    license_number = models.CharField(max_length=50, unique=True)
    is_verified = models.BooleanField(default=False)

    # What they offer
    specialties = models.ManyToManyField(Specialty, related_name="therapists", blank=True)
    languages = models.ManyToManyField(Language, related_name="therapists", blank=True)
    city = models.CharField(max_length=100, blank=True)
    offers_online = models.BooleanField(default=True)
    offers_in_person = models.BooleanField(default=False)
    price_per_session = models.DecimalField(max_digits=7, decimal_places=2)

    # Bookkeeping
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def save(self, *args, **kwargs):
        # Build a URL-friendly slug from the name the first time we save,
        # adding -2, -3, ... if another therapist already has it.
        if not self.slug:
            base = slugify(self.full_name) or "therapist"
            slug, n = base, 2
            while Therapist.objects.filter(slug=slug).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("therapists:detail", args=[self.slug])
