"""
Middleware pour restreindre l'accès par rôle :
- Commercial : uniquement /commercial/
- Magasinier : uniquement /magasinier/
Les admins (superuser/staff) conservent l'accès à tout.
"""

from django.shortcuts import redirect
from django.contrib import messages


def _is_admin(user):
    return user.is_superuser or user.is_staff


class BackOfficeRoleRestrictionMiddleware:
    """
    Commercial et magasinier n'ont accès qu'à leur espace dédié.
    Un commercial ne peut pas accéder à /gestion/, /magasinier/, /livraison/.
    Un magasinier ne peut pas accéder à /gestion/, /commercial/, /livraison/.
    """

    # Préfixes autorisés pour les commerciaux (hors admin)
    COMMERCIAL_ALLOWED_PREFIXES = (
        '/commercial/',
        '/static/',
        '/media/',
    )

    # Préfixes autorisés pour les magasiniers (hors admin)
    MAGASINIER_ALLOWED_PREFIXES = (
        '/magasinier/',
        '/static/',
        '/media/',
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and hasattr(request.user, 'profile'):
            profile = request.user.profile
            path = request.path

            # Admin : pas de restriction
            if _is_admin(request.user):
                response = self.get_response(request)
                return response

            # Commercial : uniquement /commercial/
            if profile.role == 'commercial':
                is_allowed = any(
                    path.startswith(prefix)
                    for prefix in self.COMMERCIAL_ALLOWED_PREFIXES
                )
                if not is_allowed:
                    messages.warning(
                        request,
                        "Votre compte est un compte commercial. "
                        "Vous n'avez accès qu'à l'espace commercial."
                    )
                    return redirect('commercial:dashboard')

            # Magasinier : uniquement /magasinier/
            elif profile.role == 'magasinier':
                is_allowed = any(
                    path.startswith(prefix)
                    for prefix in self.MAGASINIER_ALLOWED_PREFIXES
                )
                if not is_allowed:
                    messages.warning(
                        request,
                        "Votre compte est un compte magasinier. "
                        "Vous n'avez accès qu'à l'espace magasinier."
                    )
                    return redirect('magasinier:dashboard')

        response = self.get_response(request)
        return response
