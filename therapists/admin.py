from django.contrib import admin, messages

from .models import Language, Specialty, Therapist


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    search_fields = ["name"]
    # Fill the slug in the browser as you type the name
    prepopulated_fields = {"slug": ["name"]}


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Therapist)
class TherapistAdmin(admin.ModelAdmin):
    # Columns on the list page
    list_display = ["full_name", "city", "price_per_session", "offers_online", "is_verified", "license_number", "created_at"]
    list_display_links = ["full_name"]
    # Tick/untick "verified" straight from the list
    list_editable = ["is_verified"]
    # Sidebar filters and the search box
    list_filter = ["is_verified", "offers_online", "offers_in_person", "specialties", "languages", "city"]
    search_fields = ["first_name", "last_name", "license_number", "city"]
    date_hierarchy = "created_at"

    # Edit page: nicer pickers for many-to-many fields
    filter_horizontal = ["specialties", "languages"]
    readonly_fields = ["slug", "created_at", "updated_at"]
    fieldsets = [
        ("Person", {"fields": ["first_name", "last_name", "title", "bio", "photo_url", "slug"]}),
        ("Registration", {"fields": ["license_number", "is_verified"]}),
        ("Practice", {"fields": ["specialties", "languages", "city", "offers_online", "offers_in_person", "price_per_session"]}),
        ("Timestamps", {"fields": ["created_at", "updated_at"], "classes": ["collapse"]}),
    ]

    actions = ["mark_verified", "mark_unverified", "mark_online"]

    @admin.display(description="Name", ordering="last_name")
    def full_name(self, obj):
        return obj.full_name

    @admin.action(description="Mark selected therapists as verified")
    def mark_verified(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f"{updated} therapist(s) marked as verified.", messages.SUCCESS)

    @admin.action(description="Mark selected therapists as NOT verified")
    def mark_unverified(self, request, queryset):
        updated = queryset.update(is_verified=False)
        self.message_user(request, f"{updated} therapist(s) marked as not verified.", messages.WARNING)

    @admin.action(description="Mark as online")
    def mark_online(self, request, queryset): 
        updated = queryset.update(offers_online=True)
        self.message_user(request, f"{updated} therapist(s) marked as offering online sessions.", messages.SUCCESS)