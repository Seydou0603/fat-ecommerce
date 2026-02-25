"""Context processor pour le back-office : rôle de l'utilisateur (admin, commercial, magasinier)."""

def back_office_role(request):
    """Ajoute back_office_is_admin, back_office_is_commercial, back_office_is_magasinier pour le menu."""
    path = getattr(request, 'path', '')
    result = {}
    # Espace dédié /commercial/ ou /magasinier/ (comme /livraison/) pour les liens dans les templates
    result['use_commercial_space'] = path.startswith('/commercial/')
    result['use_magasinier_space'] = path.startswith('/magasinier/')
    if not path.startswith('/gestion/'):
        return result
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return result
    is_admin = user.is_superuser or user.is_staff
    profile = getattr(user, 'profile', None)
    is_commercial = not is_admin and profile and getattr(profile, 'role', None) == 'commercial'
    is_magasinier = not is_admin and profile and getattr(profile, 'role', None) == 'magasinier'
    result.update({
        'back_office_is_admin': is_admin,
        'back_office_is_commercial': is_commercial,
        'back_office_is_magasinier': is_magasinier,
        'back_office_limited_menu': is_commercial or is_magasinier,
    })
    return result
