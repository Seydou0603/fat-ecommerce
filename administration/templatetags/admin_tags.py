from django import template
from django.db.models import Q
from administration.models import AdminNotification

register = template.Library()


@register.simple_tag(takes_context=True)
def admin_unread_count(context):
    """Retourne le nombre de notifications non lues pour l'admin."""
    request = context.get('request')
    if request and request.user.is_authenticated:
        return AdminNotification.objects.filter(
            is_read=False
        ).filter(
            Q(recipient=request.user) | Q(recipient__isnull=True)
        ).count()
    return 0
