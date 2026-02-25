import uuid
from django.db import models
from django.conf import settings
from products.models import Product


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('accepted', 'Envoyée au magasin'),
        ('ready_for_delivery', 'Prête pour livraison'),
        ('assigned', 'Assignée à un livreur'),
        ('shipping', 'En livraison'),
        ('delivered', 'Livrée'),
        ('cancelled', 'Annulée'),
    ]

    REFUSAL_REASON_CHOICES = [
        ('', '-- Choisir un motif --'),
        ('client_absent', 'Client absent / injoignable'),
        ('client_refuse', 'Client refuse le produit'),
        ('produit_endommage', 'Produit endommagé'),
        ('produit_incorrect', 'Produit ne correspond pas à la commande'),
        ('adresse_introuvable', 'Adresse introuvable'),
        ('client_annule', 'Client a annulé la commande'),
        ('prix_conteste', 'Client conteste le prix'),
        ('delai_depasse', 'Délai de livraison dépassé'),
        ('autre', 'Autre motif'),
    ]

    # User can be null for guest checkout
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                             related_name='orders', verbose_name='Client',
                             null=True, blank=True)
    order_number = models.CharField(max_length=50, unique=True, verbose_name='Numéro de commande')

    # Delivery person assignment
    delivery_person = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                        related_name='deliveries', verbose_name='Livreur',
                                        null=True, blank=True)
    delivery_accepted = models.BooleanField(default=False, verbose_name='Livraison acceptée')
    delivered_at = models.DateTimeField(null=True, blank=True, verbose_name='Date de livraison')

    # Refusal info
    refusal_reason = models.CharField(max_length=30, choices=REFUSAL_REASON_CHOICES,
                                      blank=True, default='', verbose_name='Motif du refus')
    refusal_note = models.TextField(blank=True, default='', verbose_name='Détails du refus')

    # Client info (required for all - guest or registered)
    full_name = models.CharField(max_length=200, verbose_name='Nom complet')
    email = models.EmailField(blank=True, default='', verbose_name='Email')
    phone = models.CharField(max_length=20, verbose_name='Téléphone')

    # Address fields
    address = models.TextField(verbose_name='Adresse de livraison')
    quartier = models.CharField(max_length=100, verbose_name='Quartier')
    commune = models.CharField(max_length=100, verbose_name='Commune')
    city = models.CharField(max_length=100, verbose_name='Ville')
    additional_info = models.TextField(blank=True, verbose_name='Informations complémentaires')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES,
                              default='pending', verbose_name='Statut')
    total = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name='Total (FCFA)')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Date de commande')
    updated = models.DateTimeField(auto_now=True)

    # Workflow COMMERCIAL uniquement (le magasinier ne peut pas les modifier)
    facture_ok = models.BooleanField(default=False, verbose_name='Facture OK (commercial)')
    bon_ok = models.BooleanField(default=False, verbose_name='Bon OK (commercial)')
    commercial_validated_at = models.DateTimeField(null=True, blank=True,
                                                    verbose_name='Validée par le commercial le')
    # Annulation par le commercial (motif)
    cancel_reason = models.TextField(blank=True, default='', verbose_name='Motif d\'annulation (commercial)')

    # Assignation par le commercial à un magasinier (le magasinier ne voit que ses commandes)
    assigned_magasinier = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        related_name='orders_assigned_as_magasinier', verbose_name='Magasinier assigné',
        null=True, blank=True
    )

    # Workflow MAGASINIER uniquement (le commercial ne peut pas les modifier)
    facture_ok_magasinier = models.BooleanField(default=False, verbose_name='Facture OK (magasinier)')
    bon_ok_magasinier = models.BooleanField(default=False, verbose_name='Bon OK (magasinier)')
    fourni_ok = models.BooleanField(default=False, verbose_name='Fourni par le magasin')
    fourni_at = models.DateTimeField(null=True, blank=True, verbose_name='Fourni le')

    class Meta:
        ordering = ['-created']
        verbose_name = 'Commande'
        verbose_name_plural = 'Commandes'

    def __str__(self):
        return f'Commande {self.order_number}'

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f'FAT-{uuid.uuid4().hex[:8].upper()}'
        super().save(*args, **kwargs)

    def get_total(self):
        return sum(item.get_cost() for item in self.items.all())

    @property
    def full_address(self):
        parts = [self.address, self.quartier, self.commune, self.city]
        return ', '.join(p for p in parts if p)

    @property
    def is_guest_order(self):
        return self.user is None


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name='order_items', on_delete=models.CASCADE,
                                verbose_name='Produit')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='Prix unitaire')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Quantité')

    class Meta:
        verbose_name = 'Article commandé'
        verbose_name_plural = 'Articles commandés'

    def __str__(self):
        return f'{self.quantity}x {self.product.name}'

    def get_cost(self):
        return self.price * self.quantity


class DeliveryNotification(models.Model):
    """Notifications pour les livreurs."""
    TYPE_CHOICES = [
        ('new_assignment', 'Nouvelle commande assignée'),
        ('order_update', 'Mise à jour de commande'),
        ('system', 'Notification système'),
    ]

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                   related_name='delivery_notifications',
                                   verbose_name='Destinataire')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True,
                              related_name='notifications', verbose_name='Commande')
    notification_type = models.CharField(max_length=30, choices=TYPE_CHOICES,
                                          default='new_assignment', verbose_name='Type')
    title = models.CharField(max_length=200, verbose_name='Titre')
    message = models.TextField(verbose_name='Message')
    is_read = models.BooleanField(default=False, verbose_name='Lu')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Date')

    class Meta:
        ordering = ['-created']
        verbose_name = 'Notification livreur'
        verbose_name_plural = 'Notifications livreurs'

    def __str__(self):
        return f'{self.title} - {self.recipient.username}'
