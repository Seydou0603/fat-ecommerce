from datetime import datetime, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Count, Q, Sum
from orders.models import Order, DeliveryNotification
from .decorators import livreur_required


def _login_with_correct_backend(request, user, phone_value):
    """Connexion avec le bon backend (téléphone → PhoneAuthBackend, sinon ModelBackend)."""
    phone_clean = (phone_value or '').strip().replace(' ', '')
    if getattr(user, 'profile', None):
        profile_phone = (user.profile.phone or '').strip().replace(' ', '')
        if profile_phone == phone_clean:
            login(request, user, backend='accounts.backends.PhoneAuthBackend')
            return
    login(request, user, backend='django.contrib.auth.backends.ModelBackend')


def _normalize_phone_input(raw):
    """Ajoute +223 si absent, supprime les espaces."""
    phone = (raw or '').strip().replace(' ', '')
    if phone and not phone.startswith('+'):
        phone = '+223' + phone
    return phone


def delivery_login(request):
    """Page de connexion réservée aux livreurs et admins."""
    if request.user.is_authenticated:
        if hasattr(request.user, 'profile') and request.user.profile.is_livreur:
            return redirect('delivery:dashboard')
        if request.user.is_superuser or request.user.is_staff:
            return redirect('delivery:dashboard')
        logout(request)

    if request.method == 'POST':
        raw_phone = request.POST.get('phone', '').strip()
        phone = _normalize_phone_input(raw_phone)
        password = request.POST.get('password', '')

        user = authenticate(request, username=phone, password=password)
        if user is not None:
            is_livreur = hasattr(user, 'profile') and user.profile.is_livreur
            is_admin = user.is_superuser or user.is_staff

            if is_livreur or is_admin:
                _login_with_correct_backend(request, user, phone)
                messages.success(request, f'Bienvenue, {user.first_name or user.username} !')
                return redirect('delivery:dashboard')
            else:
                messages.error(request, 'Accès réservé aux livreurs. Ce compte n\'est pas autorisé.')
        else:
            messages.error(request, 'Téléphone ou mot de passe incorrect.')

    return render(request, 'delivery/login.html')


def delivery_logout(request):
    """Déconnexion du livreur, redirige vers la page login livreur."""
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('delivery:login')


@livreur_required
def dashboard(request):
    """Tableau de bord du livreur. Les livreurs ne voient que les commandes prêtes pour livraison ou assignées à eux."""
    user = request.user

    # Commandes récentes visibles par le livreur : assignées à lui ou prêtes pour livraison
    all_recent_orders = Order.objects.filter(
        Q(delivery_person=user) | Q(delivery_person=None, status='ready_for_delivery')
    ).exclude(status='cancelled').order_by('-created')[:10]

    # Commandes DISPONIBLES : uniquement celles mises sur la page livreur par le magasinier (prêtes, sans livreur)
    available_orders = Order.objects.filter(
        delivery_person=None,
        status='ready_for_delivery'
    ).order_by('-created')

    # Commandes assignées à CE livreur (en cours)
    my_orders = Order.objects.filter(
        delivery_person=user
    ).exclude(status__in=['delivered', 'cancelled'])

    # Nouvelles commandes assignées (non encore acceptées)
    pending_assignments = Order.objects.filter(
        delivery_person=user,
        delivery_accepted=False
    ).exclude(status__in=['delivered', 'cancelled'])

    # Statistiques
    total_delivered = Order.objects.filter(
        delivery_person=user, status='delivered'
    ).count()
    total_in_progress = Order.objects.filter(
        delivery_person=user, status='shipping'
    ).count()
    total_available = available_orders.count()

    # Notifications non lues
    unread_notifications = DeliveryNotification.objects.filter(
        recipient=user, is_read=False
    ).count()

    context = {
        'all_recent_orders': all_recent_orders,
        'available_orders': available_orders,
        'my_orders': my_orders,
        'pending_assignments': pending_assignments,
        'total_delivered': total_delivered,
        'total_in_progress': total_in_progress,
        'total_available': total_available,
        'unread_notifications': unread_notifications,
    }
    return render(request, 'delivery/dashboard.html', context)


@livreur_required
def all_orders(request):
    """Voir les commandes visibles par le livreur : assignées à lui ou prêtes pour livraison (page livreur)."""
    user = request.user
    status_filter = request.GET.get('status', '')

    orders = Order.objects.filter(
        Q(delivery_person=user) | Q(delivery_person=None, status='ready_for_delivery')
    ).exclude(status='cancelled')

    if status_filter:
        orders = orders.filter(status=status_filter)

    context = {
        'orders': orders,
        'status_filter': status_filter,
    }
    return render(request, 'delivery/all_orders.html', context)


@livreur_required
def assigned_orders(request):
    """Liste des commandes assignées au livreur."""
    user = request.user
    status_filter = request.GET.get('status', '')

    orders = Order.objects.filter(delivery_person=user)

    if status_filter:
        orders = orders.filter(status=status_filter)
    else:
        orders = orders.exclude(status__in=['delivered', 'cancelled'])

    context = {
        'orders': orders,
        'status_filter': status_filter,
    }
    return render(request, 'delivery/assigned_orders.html', context)


@livreur_required
def order_detail(request, order_number):
    """Détail d'une commande (assignée à moi OU disponible sur la page livreur)."""
    order = get_object_or_404(Order, order_number=order_number)
    is_mine = order.delivery_person == request.user
    # Disponible = mise sur la page livreur par le magasinier (prête pour livraison, sans livreur)
    is_available = order.delivery_person is None and order.status == 'ready_for_delivery'
    is_admin = request.user.is_superuser or request.user.is_staff
    if not is_mine and not is_available and not is_admin:
        messages.error(request, "Vous ne pouvez pas accéder à cette commande.")
        return redirect('delivery:all_orders')
    return render(request, 'delivery/order_detail.html', {'order': order})


@livreur_required
def take_order(request, order_number):
    """Le livreur prend une commande disponible sur la page livreur (mise par le magasinier)."""
    if request.method != 'POST':
        return redirect('delivery:all_orders')

    order = get_object_or_404(
        Order,
        order_number=order_number,
        delivery_person=None,
        status='ready_for_delivery'
    )

    # S'auto-assigner la commande
    order.delivery_person = request.user
    order.delivery_accepted = True
    order.status = 'shipping'
    order.save()

    DeliveryNotification.objects.create(
        recipient=request.user,
        order=order,
        notification_type='order_update',
        title='Commande prise en charge',
        message=f'Vous avez pris en charge la commande {order.order_number} '
                f'de {order.full_name} ({order.commune}).'
    )

    messages.success(request, f'Commande {order.order_number} prise en charge ! Bonne livraison.')
    return redirect('delivery:order_detail', order_number=order.order_number)


@livreur_required
def accept_delivery(request, order_number):
    """Accepter une livraison assignée par l'admin."""
    if request.method != 'POST':
        return redirect('delivery:assigned_orders')

    order = get_object_or_404(
        Order,
        order_number=order_number,
        delivery_person=request.user,
        delivery_accepted=False
    )

    order.delivery_accepted = True
    order.status = 'shipping'
    order.save()

    DeliveryNotification.objects.create(
        recipient=request.user,
        order=order,
        notification_type='order_update',
        title='Livraison acceptée',
        message=f'Vous avez accepté la livraison de la commande {order.order_number}.'
    )

    messages.success(request, f'Livraison de la commande {order.order_number} acceptée !')
    return redirect('delivery:order_detail', order_number=order.order_number)


@livreur_required
def confirm_delivery(request, order_number):
    """Confirmer qu'une livraison a été effectuée."""
    if request.method != 'POST':
        return redirect('delivery:assigned_orders')

    order = get_object_or_404(
        Order,
        order_number=order_number,
        delivery_person=request.user,
        delivery_accepted=True
    )

    order.status = 'delivered'
    order.delivered_at = timezone.now()
    order.save()

    DeliveryNotification.objects.create(
        recipient=request.user,
        order=order,
        notification_type='order_update',
        title='Livraison confirmée',
        message=f'La commande {order.order_number} a été livrée avec succès.'
    )

    messages.success(request, f'Commande {order.order_number} marquée comme livrée !')
    return redirect('delivery:delivery_history')


@livreur_required
def cancel_order(request, order_number):
    """Annuler une commande (client a refusé le produit)."""
    if request.method != 'POST':
        return redirect('delivery:assigned_orders')

    order = get_object_or_404(
        Order,
        order_number=order_number,
        delivery_person=request.user,
    )

    # On ne peut annuler que les commandes en cours (pas déjà livrées/annulées)
    if order.status in ('delivered', 'cancelled'):
        messages.error(request, 'Cette commande ne peut plus être annulée.')
        return redirect('delivery:order_detail', order_number=order.order_number)

    refusal_reason = request.POST.get('refusal_reason', '').strip()
    refusal_note = request.POST.get('refusal_note', '').strip()

    # Le motif est obligatoire
    if not refusal_reason:
        messages.error(request, 'Veuillez sélectionner un motif de refus.')
        return redirect('delivery:order_detail', order_number=order.order_number)

    # Si "autre" est choisi, le détail est obligatoire
    if refusal_reason == 'autre' and not refusal_note:
        messages.error(request, 'Veuillez préciser le motif dans les détails.')
        return redirect('delivery:order_detail', order_number=order.order_number)

    order.status = 'cancelled'
    order.refusal_reason = refusal_reason
    order.refusal_note = refusal_note
    order.save()

    # Récupérer le libellé du motif
    reason_display = dict(Order.REFUSAL_REASON_CHOICES).get(refusal_reason, refusal_reason)

    # Créer une notification
    message_text = (
        f'La commande {order.order_number} de {order.full_name} a été annulée.\n'
        f'Motif : {reason_display}'
    )
    if refusal_note:
        message_text += f'\nDétails : {refusal_note}'

    DeliveryNotification.objects.create(
        recipient=request.user,
        order=order,
        notification_type='order_update',
        title='Commande annulée',
        message=message_text,
    )

    messages.success(
        request,
        f'Commande {order.order_number} annulée. Motif : {reason_display}'
    )
    return redirect('delivery:delivery_history')


@livreur_required
def delivery_history(request):
    """Historique des livraisons du livreur."""
    user = request.user
    status_filter = request.GET.get('status', '')

    orders = Order.objects.filter(
        delivery_person=user,
        status__in=['delivered', 'cancelled']
    )

    if status_filter in ('delivered', 'cancelled'):
        orders = orders.filter(status=status_filter)

    context = {
        'orders': orders,
        'status_filter': status_filter,
    }
    return render(request, 'delivery/delivery_history.html', context)


@livreur_required
def notifications(request):
    """Liste des notifications du livreur."""
    user = request.user
    notifs = DeliveryNotification.objects.filter(recipient=user)

    # Marquer toutes comme lues
    notifs.filter(is_read=False).update(is_read=True)

    return render(request, 'delivery/notifications.html', {'notifications': notifs})


@livreur_required
def statistics(request):
    """Statistiques personnelles du livreur."""
    user = request.user

    total_delivered = Order.objects.filter(
        delivery_person=user, status='delivered'
    ).count()

    total_in_progress = Order.objects.filter(
        delivery_person=user, status='shipping'
    ).count()

    total_assigned = Order.objects.filter(
        delivery_person=user
    ).count()

    total_cancelled = Order.objects.filter(
        delivery_person=user, status='cancelled'
    ).count()

    # Livraisons récentes (30 derniers jours)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_delivered = Order.objects.filter(
        delivery_person=user,
        status='delivered',
        delivered_at__gte=thirty_days_ago
    ).count()

    # Montant total livré
    from django.db.models import Sum
    total_amount = Order.objects.filter(
        delivery_person=user, status='delivered'
    ).aggregate(total=Sum('total'))['total'] or 0

    context = {
        'total_delivered': total_delivered,
        'total_in_progress': total_in_progress,
        'total_assigned': total_assigned,
        'total_cancelled': total_cancelled,
        'recent_delivered': recent_delivered,
        'total_amount': total_amount,
    }
    return render(request, 'delivery/statistics.html', context)


@livreur_required
def check_new_orders(request):
    """API JSON : vérifie s'il y a de nouvelles commandes depuis le dernier check."""
    last_check = request.GET.get('since', '')

    try:
        since = datetime.fromisoformat(last_check)
        if timezone.is_naive(since):
            since = timezone.make_aware(since)
    except (ValueError, TypeError):
        since = timezone.now() - timedelta(seconds=30)

    # Nouvelles commandes disponibles pour ce livreur (prêtes pour livraison sans assignation)
    new_orders = Order.objects.filter(
        created__gt=since,
        delivery_person=None,
        status='ready_for_delivery',
    ).order_by('-created')

    # Notifications non lues pour ce livreur
    unread_count = DeliveryNotification.objects.filter(
        recipient=request.user,
        is_read=False,
    ).count()

    orders_data = []
    for order in new_orders[:5]:
        orders_data.append({
            'order_number': order.order_number,
            'full_name': order.full_name,
            'commune': order.commune,
            'total': str(order.total),
            'created': order.created.isoformat(),
        })

    return JsonResponse({
        'new_count': new_orders.count(),
        'orders': orders_data,
        'unread_notifications': unread_count,
        'server_time': timezone.now().isoformat(),
    })
