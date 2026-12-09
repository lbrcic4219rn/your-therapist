from django import forms

from .models import Language, Specialty


class TherapistFilterForm(forms.Form):
    """Search/filter options for the public therapist list.

    Every field is optional: an empty field means "don't filter on this".
    The form is filled from the URL (?q=...&specialty=...), not from a POST.
    """

    q = forms.CharField(
        label="Search",
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Name or keyword", "type": "search"}),
    )
    specialty = forms.ModelChoiceField(
        queryset=Specialty.objects.all(),
        to_field_name="slug",  # URL says ?specialty=anxiety instead of ?specialty=3
        required=False,
        empty_label="Any specialty",
    )
    language = forms.ModelChoiceField(
        queryset=Language.objects.all(),
        required=False,
        empty_label="Any language",
    )
    city = forms.CharField(required=False, widget=forms.TextInput(attrs={"placeholder": "Any city"}))
    max_price = forms.DecimalField(
        label="Max price", required=False, min_value=0, decimal_places=2,
        widget=forms.NumberInput(attrs={"placeholder": "Any", "step": "1"}),
    )
    online = forms.BooleanField(label="Online sessions", required=False)
    in_person = forms.BooleanField(label="In-person sessions", required=False)
