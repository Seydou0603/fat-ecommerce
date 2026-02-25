from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """Créer un profil automatiquement pour tout nouvel utilisateur."""
    if created:
        Profile.objects.get_or_create(user=instance, defaults={'phone': ''})


@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    """Sauvegarder le profil quand l'utilisateur est sauvegardé."""
    if hasattr(instance, 'profile'):
        instance.profile.save()
