from django.http import HttpResponse


def therapist_list(request):
    """Temporary list page. Later it will show therapists from the database."""
    return HttpResponse("<h1>Therapists</h1><p>Coming soon: a list of verified therapists.</p>")

def therapist_about(request): 
    return HttpResponse("<h1>Therapists</h1><p>Coming soon: about section of site.</p>")

def therapist_detail(request, slug):
    """Temporary profile page. `slug` comes from the URL, e.g. /therapists/ana-horvat/."""
    return HttpResponse(f"<h1>Therapist profile</h1><p>You asked for: {slug}</p>")
