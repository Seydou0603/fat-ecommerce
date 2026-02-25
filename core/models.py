from django.db import models


class SiteSettings(models.Model):
    """
    Paramètres généraux du site (une seule instance).
    L'admin peut modifier le numéro, les liens sociaux et toutes les options.
    """
    # Identifiant pour le singleton (on n'utilise qu'une seule ligne)
    name = models.CharField(
        max_length=100, default="Paramètres du site",
        verbose_name="Nom", editable=False
    )

    # Contact
    phone = models.CharField(
        max_length=30, blank=True,
        verbose_name="Téléphone",
        help_text="Ex: +223 XX XX XX XX"
    )
    email = models.EmailField(
        blank=True,
        verbose_name="Email de contact",
        help_text="Ex: contact@fat-store.com"
    )
    address = models.CharField(
        max_length=255, blank=True,
        verbose_name="Adresse",
        help_text="Ex: Bamako, Mali"
    )
    schedule = models.CharField(
        max_length=100, blank=True,
        verbose_name="Horaires d'ouverture",
        help_text="Ex: Lun-Sam: 8h-18h"
    )

    # Réseaux sociaux (URLs complètes)
    facebook_url = models.URLField(
        max_length=500, blank=True,
        verbose_name="Lien Facebook"
    )
    instagram_url = models.URLField(
        max_length=500, blank=True,
        verbose_name="Lien Instagram"
    )
    whatsapp_number = models.CharField(
        max_length=30, blank=True,
        verbose_name="Numéro WhatsApp",
        help_text="Numéro avec indicatif sans +, ex: 22300000000 pour le lien wa.me"
    )
    tiktok_url = models.URLField(
        max_length=500, blank=True,
        verbose_name="Lien TikTok"
    )

    # Options du site
    site_name = models.CharField(
        max_length=100, blank=True,
        verbose_name="Nom du site",
        default="FAT"
    )
    site_tagline = models.CharField(
        max_length=200, blank=True,
        verbose_name="Slogan / Description courte",
        help_text="Ex: Furniture Accessories Textiles"
    )
    promo_marquee_text = models.TextField(
        blank=True,
        verbose_name="Texte bandeau promo",
        help_text="Lignes séparées par des retours à la ligne. Chaque ligne défile dans le bandeau."
    )
    free_delivery_min = models.PositiveIntegerField(
        null=True, blank=True,
        verbose_name="Montant minimum livraison gratuite (FCFA)",
        help_text="Ex: 30000 pour 'Livraison gratuite à partir de 30 000 FCFA'"
    )
    copyright_text = models.CharField(
        max_length=255, blank=True,
        verbose_name="Texte copyright footer",
        help_text="Ex: © 2026 FAT - Tous droits réservés."
    )

    updated = models.DateTimeField(auto_now=True, verbose_name="Modifié le")

    class Meta:
        verbose_name = "Paramètres du site"
        verbose_name_plural = "Paramètres du site"

    def __str__(self):
        return self.name or "Paramètres du site"

    def get_whatsapp_link(self):
        """Retourne l'URL wa.me avec le numéro (sans + et sans espaces)."""
        if not self.whatsapp_number:
            return ""
        num = "".join(c for c in self.whatsapp_number if c.isdigit())
        return f"https://wa.me/{num}" if num else ""

    def promo_marquee_lines(self):
        """Retourne les lignes du bandeau promo (pour le template)."""
        if not self.promo_marquee_text:
            return []
        return [s.strip() for s in self.promo_marquee_text.strip().splitlines() if s.strip()]


class ContactMessage(models.Model):
    """Message envoyé depuis la page contact (consultable en admin)."""
    SUBJECT_CHOICES = [
        ('', '-- Choisir un sujet --'),
        ('question', 'Question sur un produit'),
        ('order', 'Commande / Livraison'),
        ('quote', 'Demande de devis'),
        ('partnership', 'Partenariat'),
        ('other', 'Autre'),
    ]
    name = models.CharField(max_length=150, verbose_name="Nom complet")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=30, blank=True, verbose_name="Téléphone")
    subject = models.CharField(
        max_length=30, choices=SUBJECT_CHOICES,
        default='', blank=True, verbose_name="Sujet"
    )
    message = models.TextField(verbose_name="Message")
    created = models.DateTimeField(auto_now_add=True, verbose_name="Reçu le")
    read = models.BooleanField(default=False, verbose_name="Lu")

    class Meta:
        ordering = ['-created']
        verbose_name = "Message contact"
        verbose_name_plural = "Messages contact"

    def __str__(self):
        return f"{self.name} – {self.get_subject_display() or 'Sans sujet'} ({self.created.date()})"
