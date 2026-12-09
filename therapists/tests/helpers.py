from itertools import count

from therapists.models import Therapist

_license_numbers = count(1)


def make_therapist(**fields):
    """Create a therapist with sensible defaults; override any field you care about.

    make_therapist(first_name="Ana", is_verified=True, city="Zagreb")
    """
    defaults = {
        "first_name": "Test",
        "last_name": "Therapist",
        "license_number": f"TEST-{next(_license_numbers)}",
        "price_per_session": 50,
        "is_verified": True,
    }
    defaults.update(fields)
    return Therapist.objects.create(**defaults)
