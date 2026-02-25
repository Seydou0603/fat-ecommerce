from orders.models import DeliveryNotification


def delivery_context(request):
    """Ajoute le compteur de notifications non lues pour les livreurs."""
    context = {
        'unread_delivery_notifications': 0,
        'is_livreur': False,
    }
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        if request.user.profile.is_livreur:
            context['is_livreur'] = True
            context['unread_delivery_notifications'] = DeliveryNotification.objects.filter(
                recipient=request.user, is_read=False
            ).count()
    return context
