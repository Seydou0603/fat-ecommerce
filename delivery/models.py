from django.contrib.auth.models import User, UserManager


class LivreurManager(UserManager):
    """Manager qui filtre uniquement les utilisateurs avec le rôle livreur."""

    def get_queryset(self):
        return super().get_queryset().filter(profile__role='livreur')


class Livreur(User):
    """Modèle proxy pour gérer les livreurs dans une section admin dédiée."""

    objects = LivreurManager()

    class Meta:
        proxy = True
        verbose_name = 'Livreur'
        verbose_name_plural = 'Livreurs'
