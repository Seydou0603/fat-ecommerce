from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def livreur_required(view_func):
    """Décorateur qui vérifie que l'utilisateur est un livreur ou admin."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Non connecté : rediriger vers la page login livreur
        if not request.user.is_authenticated:
            return redirect('delivery:login')

        # Admin/staff : accès autorisé
        if request.user.is_superuser or request.user.is_staff:
            return view_func(request, *args, **kwargs)

        # Livreur : accès autorisé
        if hasattr(request.user, 'profile') and request.user.profile.is_livreur:
            return view_func(request, *args, **kwargs)

        # Client : accès refusé
        messages.error(request, "Accès réservé aux livreurs.")
        return redirect('delivery:login')
    return wrapper
