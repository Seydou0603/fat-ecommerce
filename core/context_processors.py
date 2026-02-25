from .models import SiteSettings


def site_settings(request):
    """Injecte les paramètres du site dans le contexte de toutes les vues."""
    try:
        settings = SiteSettings.objects.first()
        if not settings:
            # Créer l'instance par défaut au premier accès (après migration)
            settings = SiteSettings.objects.create(
                name="Paramètres du site",
                site_name="FAT",
                phone="+223 XX XX XX XX",
                email="contact@fat-store.com",
                address="Bamako, Mali",
                schedule="Lun-Sam: 8h-18h",
                copyright_text="© 2026 FAT - Furniture Accessories Textiles. Tous droits réservés.",
            )
    except Exception:
        # Table pas encore créée (migration non appliquée) : objet factice pour éviter les erreurs
        class FallbackSettings:
            site_name = "FAT"
            site_tagline = "Furniture Accessories Textiles"
            phone = "+223 XX XX XX XX"
            email = "contact@fat-store.com"
            address = "Bamako, Mali"
            schedule = "Lun-Sam: 8h-18h"
            copyright_text = "© 2026 FAT. Tous droits réservés."
            facebook_url = instagram_url = tiktok_url = whatsapp_number = promo_marquee_text = ""
            free_delivery_min = None

            def promo_marquee_lines(self):
                return []

            def get_whatsapp_link(self):
                return ""

        settings = FallbackSettings()
    return {"site_settings": settings}
