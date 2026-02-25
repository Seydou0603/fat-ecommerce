from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def _is_admin(user):
    return user.is_superuser or user.is_staff


def _is_commercial(user):
    return hasattr(user, 'profile') and user.profile.is_commercial


def _is_magasinier(user):
    return hasattr(user, 'profile') and user.profile.is_magasinier


def back_office_required(view_func):
    """Accès : admin, commercial ou magasinier."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('administration:login')
        if _is_admin(request.user) or _is_commercial(request.user) or _is_magasinier(request.user):
            return view_func(request, *args, **kwargs)
        messages.error(request, "Accès réservé au back-office.")
        return redirect('administration:login')
    return wrapper


def admin_required(view_func):
    """Décorateur qui vérifie que l'utilisateur est un admin (superuser ou staff)."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('administration:login')

        if request.user.is_superuser or request.user.is_staff:
            return view_func(request, *args, **kwargs)

        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect('administration:login')
    return wrapper


def commercial_required(view_func):
    """Accès : admin ou commercial."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('administration:login')
        if _is_admin(request.user) or _is_commercial(request.user):
            return view_func(request, *args, **kwargs)
        messages.error(request, "Accès réservé au commercial.")
        return redirect('administration:dashboard')
    return wrapper


def magasinier_required(view_func):
    """Accès : admin ou magasinier."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('administration:login')
        if _is_admin(request.user) or _is_magasinier(request.user):
            return view_func(request, *args, **kwargs)
        messages.error(request, "Accès réservé au magasinier.")
        return redirect('administration:dashboard')
    return wrapper


def commercial_space_required(view_func):
    """Pour l'espace dédié /commercial/ : redirige vers commercial:login si non autorisé."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('commercial:login')
        if _is_admin(request.user) or _is_commercial(request.user):
            return view_func(request, *args, **kwargs)
        messages.error(request, "Accès réservé à l'espace commercial.")
        return redirect('commercial:login')
    return wrapper


def magasinier_space_required(view_func):
    """Pour l'espace dédié /magasinier/ : redirige vers magasinier:login si non autorisé."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('magasinier:login')
        if _is_admin(request.user) or _is_magasinier(request.user):
            return view_func(request, *args, **kwargs)
        messages.error(request, "Accès réservé à l'espace magasinier.")
        return redirect('magasinier:login')
    return wrapper
