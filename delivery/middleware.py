from django.shortcuts import redirect
from django.contrib import messages


class LivreurRestrictionMiddleware:
    """
    Middleware qui empêche les comptes livreurs d'accéder à l'espace vente du site.
    Les livreurs sont redirigés automatiquement vers /livraison/.
    
    URLs autorisées pour les livreurs :
    - /livraison/ (espace livraison)
    - /admin/ (si admin/staff)
    - /static/ et /media/ (fichiers statiques)
    """

    # Préfixes d'URL autorisés pour les livreurs
    ALLOWED_PREFIXES = (
        '/livraison/',
        '/admin/',
        '/static/',
        '/media/',
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Vérifier seulement si l'utilisateur est authentifié
        if request.user.is_authenticated:
            # Vérifier si c'est un livreur
            is_livreur = (
                hasattr(request.user, 'profile')
                and request.user.profile.role == 'livreur'
            )

            if is_livreur:
                path = request.path

                # Vérifier si le chemin est autorisé
                is_allowed = any(
                    path.startswith(prefix)
                    for prefix in self.ALLOWED_PREFIXES
                )

                if not is_allowed:
                    # Rediriger vers l'espace livraison
                    messages.warning(
                        request,
                        "Votre compte est un compte livreur. "
                        "Vous n'avez pas accès à l'espace vente."
                    )
                    return redirect('delivery:dashboard')

        response = self.get_response(request)
        return response
