from django.db import models
from django.conf import settings


class AdminNotification(models.Model):
    """Notifications internes pour l'administration."""
    TYPE_CHOICES = [
        ('new_order', 'Nouvelle commande'),
        ('order_sent_to_warehouse', 'Commande envoyée au magasin'),
        ('order_delivered', 'Commande livrée'),
        ('order_cancelled', 'Commande annulée'),
        ('low_stock', 'Stock faible'),
        ('new_user', 'Nouvel utilisateur'),
        ('system', 'Notification système'),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='admin_notifications', verbose_name='Destinataire',
        null=True, blank=True,
        help_text='Si vide, visible par tous les admins'
    )
    notification_type = models.CharField(
        max_length=30, choices=TYPE_CHOICES,
        default='system', verbose_name='Type'
    )
    title = models.CharField(max_length=200, verbose_name='Titre')
    message = models.TextField(verbose_name='Message')
    link = models.CharField(max_length=500, blank=True, verbose_name='Lien')
    is_read = models.BooleanField(default=False, verbose_name='Lu')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Date')

    class Meta:
        ordering = ['-created']
        verbose_name = 'Notification admin'
        verbose_name_plural = 'Notifications admin'

    def __str__(self):
        return f'{self.title}'
