from django.db import models
from django.conf import settings


class Profile(models.Model):
    ROLE_CHOICES = [
        ('client', 'Client'),
        ('livreur', 'Livreur'),
        ('commercial', 'Commercial'),
        ('magasinier', 'Magasinier'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client',
                            verbose_name='Rôle')
    phone = models.CharField(max_length=20, blank=True, default='', verbose_name='Téléphone')
    address = models.TextField(blank=True, verbose_name='Adresse')
    commune = models.CharField(max_length=100, blank=True, verbose_name='Commune')
    quartier = models.CharField(max_length=100, blank=True, verbose_name='Quartier')
    city = models.CharField(max_length=100, blank=True, verbose_name='Ville')

    class Meta:
        verbose_name = 'Profil'
        verbose_name_plural = 'Profils'

    def __str__(self):
        return f'Profil de {self.user.username}'

    @property
    def is_livreur(self):
        return self.role == 'livreur'

    @property
    def is_commercial(self):
        return self.role == 'commercial'

    @property
    def is_magasinier(self):
        return self.role == 'magasinier'

    @property
    def full_address(self):
        parts = [self.address, self.quartier, self.commune, self.city]
        return ', '.join(p for p in parts if p)
