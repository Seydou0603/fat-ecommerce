from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse
from .models import SiteSettings, ContactMessage, ContactMessage


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """Admin pour les paramètres généraux du site (une seule instance)."""
    list_display = ("name", "phone", "email", "updated")
    readonly_fields = ("updated", "name")

    fieldsets = (
        ("Identité", {
            "fields": ("site_name", "site_tagline", "copyright_text"),
        }),
        ("Contact", {
            "fields": ("phone", "email", "address", "schedule"),
        }),
        ("Réseaux sociaux", {
            "fields": ("facebook_url", "instagram_url", "whatsapp_number", "tiktok_url"),
        }),
        ("Options du site", {
            "fields": ("promo_marquee_text", "free_delivery_min"),
        }),
        ("Système", {
            "fields": ("name", "updated"),
            "classes": ("collapse",),
        }),
    )

    def has_add_permission(self, request):
        # Une seule instance autorisée
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        """Rediriger la liste vers l'édition de l'unique instance (ou création)."""
        obj = SiteSettings.objects.first()
        if obj:
            return redirect(reverse("admin:core_sitesettings_change", args=[obj.pk]))
        return redirect(reverse("admin:core_sitesettings_add"))


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'read', 'created')
    list_filter = ('read', 'subject', 'created')
    search_fields = ('name', 'email', 'message')
    readonly_fields = ('name', 'email', 'phone', 'subject', 'message', 'created')
    list_editable = ('read',)

    def has_add_permission(self, request):
        return False
