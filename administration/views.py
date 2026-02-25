import csv
import io
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Sum, Count, Q, F
from django.utils.text import slugify

from orders.models import Order, OrderItem, DeliveryNotification
from products.models import Product, Category, Favorite
from accounts.models import Profile
from .models import AdminNotification
from .decorators import (
    admin_required, back_office_required, commercial_required, magasinier_required,
    _is_admin, _is_commercial, _is_magasinier,
)
from .forms import (
    ProductForm, CategoryForm,
    UserCreateForm, UserEditForm,
    PersonnelCreateForm, PersonnelEditForm,
    OrderAssignForm, OrderStatusForm,
    OrderCommercialValidateForm, OrderCommercialCancelForm, OrderMagasinierForm,
)


def _normalize_phone_input(raw):
    """Ajoute +223 si absent, supprime les espaces."""
    phone = (raw or '').strip().replace(' ', '')
    if phone and not phone.startswith('+'):
        phone = '+223' + phone
    return phone


def _redirect_commercial(request, view_name, **kwargs):
    """Redirige vers l'espace commercial (namespace commercial:) ou administration selon l'URL."""
    if request.path.startswith('/commercial/'):
        return redirect('commercial:' + view_name, **kwargs)
    return redirect('administration:commercial_' + view_name, **kwargs)


def _redirect_magasinier(request, view_name, **kwargs):
    """Redirige vers l'espace magasinier (namespace magasinier:) ou administration selon l'URL."""
    if request.path.startswith('/magasinier/'):
        return redirect('magasinier:' + view_name, **kwargs)
    return redirect('administration:magasinier_' + view_name, **kwargs)


# ═══════════════════════════════════════════════════════════
#  AUTHENTIFICATION
# ═══════════════════════════════════════════════════════════

def _redirect_after_login(user):
    """Redirection après connexion : admin -> /gestion/, commercial -> /commercial/, magasinier -> /magasinier/."""
    if user.is_superuser or user.is_staff:
        return 'administration:dashboard'
    if hasattr(user, 'profile'):
        if user.profile.role == 'commercial':
            return 'commercial:dashboard'
        if user.profile.role == 'magasinier':
            return 'magasinier:dashboard'
    return 'administration:dashboard'


def admin_login(request):
    """Page de connexion du back-office (admin, commercial, magasinier)."""
    if request.user.is_authenticated:
        if _can_access_back_office(request.user):
            return redirect(_redirect_after_login(request.user))
        logout(request)

    if request.method == 'POST':
        raw_phone = request.POST.get('phone', '').strip()
        phone = _normalize_phone_input(raw_phone)
        password = request.POST.get('password', '')
        user = authenticate(request, username=phone, password=password)

        if user is not None:
            if _can_access_back_office(user):
                _login_with_correct_backend(request, user, phone)
                messages.success(request, f'Bienvenue, {user.first_name or user.username} !')
                return redirect(_redirect_after_login(user))
            else:
                messages.error(request, "Accès réservé au back-office (admin, commercial, magasinier).")
        else:
            messages.error(request, "Téléphone ou mot de passe incorrect.")

    return render(request, 'administration/login.html')


def _login_with_correct_backend(request, user, phone_value):
    """Connexion avec le bon backend (téléphone → PhoneAuthBackend, sinon ModelBackend pour username)."""
    phone_clean = phone_value.strip().replace(' ', '')
    if getattr(user, 'profile', None):
        profile_phone = (user.profile.phone or '').strip().replace(' ', '')
        if profile_phone == phone_clean:
            login(request, user, backend='accounts.backends.PhoneAuthBackend')
            return
    login(request, user, backend='django.contrib.auth.backends.ModelBackend')


def _can_access_back_office(user):
    """Vérifie si l'utilisateur peut accéder au back-office."""
    if user.is_superuser or user.is_staff:
        return True
    if hasattr(user, 'profile'):
        return user.profile.role in ('commercial', 'magasinier')
    return False


def admin_logout(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('administration:login')


# ═══════════════════════════════════════════════════════════
#  CONNEXION ESPACES DÉDIÉS (comme /livraison/ pour livreurs)
# ═══════════════════════════════════════════════════════════

def commercial_login(request):
    """Page de connexion réservée à l'espace commercial (comme livraison pour les livreurs)."""
    if request.user.is_authenticated:
        if _is_admin(request.user) or _is_commercial(request.user):
            return redirect('commercial:dashboard')
        logout(request)
    if request.method == 'POST':
        raw_phone = request.POST.get('phone', '').strip()
        phone = _normalize_phone_input(raw_phone)
        password = request.POST.get('password', '')
        user = authenticate(request, username=phone, password=password)
        if user is not None:
            if _is_admin(user) or _is_commercial(user):
                _login_with_correct_backend(request, user, phone)
                messages.success(request, f'Bienvenue, {user.first_name or user.username} !')
                return redirect('commercial:dashboard')
            messages.error(request, "Accès réservé à l'espace commercial. Ce compte n'est pas autorisé.")
        else:
            messages.error(request, "Téléphone ou mot de passe incorrect.")
    return render(request, 'administration/commercial/login.html')


def commercial_logout(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('commercial:login')


def magasinier_login(request):
    """Page de connexion réservée à l'espace magasinier (comme livraison pour les livreurs)."""
    if request.user.is_authenticated:
        if _is_admin(request.user) or _is_magasinier(request.user):
            return redirect('magasinier:dashboard')
        logout(request)
    if request.method == 'POST':
        raw_phone = request.POST.get('phone', '').strip()
        phone = _normalize_phone_input(raw_phone)
        password = request.POST.get('password', '')
        user = authenticate(request, username=phone, password=password)
        if user is not None:
            if _is_admin(user) or _is_magasinier(user):
                _login_with_correct_backend(request, user, phone)
                messages.success(request, f'Bienvenue, {user.first_name or user.username} !')
                return redirect('magasinier:dashboard')
            messages.error(request, "Accès réservé à l'espace magasinier. Ce compte n'est pas autorisé.")
        else:
            messages.error(request, "Téléphone ou mot de passe incorrect.")
    return render(request, 'administration/magasinier/login.html')


def magasinier_logout(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('magasinier:login')


# ═══════════════════════════════════════════════════════════
#  TABLEAU DE BORD
# ═══════════════════════════════════════════════════════════

@back_office_required
def dashboard(request):
    """Tableau de bord principal avec chiffres clés."""
    today = timezone.now()
    thirty_days_ago = today - timedelta(days=30)
    seven_days_ago = today - timedelta(days=7)

    # Statistiques globales
    total_orders = Order.objects.count()
    total_revenue = Order.objects.filter(
        status='delivered'
    ).aggregate(total=Sum('total'))['total'] or 0

    total_products = Product.objects.count()
    total_users = User.objects.filter(profile__role='client').count()
    total_livreurs = User.objects.filter(profile__role='livreur').count()

    # Commandes par statut
    pending_orders = Order.objects.filter(status='pending').count()
    shipping_orders = Order.objects.filter(status='shipping').count()
    delivered_orders = Order.objects.filter(status='delivered').count()
    cancelled_orders = Order.objects.filter(status='cancelled').count()

    # Dernières commandes
    recent_orders = Order.objects.all()[:10]

    # Ventes des 30 derniers jours
    monthly_revenue = Order.objects.filter(
        status='delivered',
        delivered_at__gte=thirty_days_ago
    ).aggregate(total=Sum('total'))['total'] or 0

    monthly_orders = Order.objects.filter(
        created__gte=thirty_days_ago
    ).count()

    # Ventes de la semaine
    weekly_revenue = Order.objects.filter(
        status='delivered',
        delivered_at__gte=seven_days_ago
    ).aggregate(total=Sum('total'))['total'] or 0

    # Produits en stock faible (< 5)
    low_stock_products = Product.objects.filter(stock__lt=5, available=True)

    # Notifications non lues
    unread_notifications = AdminNotification.objects.filter(
        is_read=False
    ).filter(
        Q(recipient=request.user) | Q(recipient__isnull=True)
    ).count()

    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'total_products': total_products,
        'total_users': total_users,
        'total_livreurs': total_livreurs,
        'pending_orders': pending_orders,
        'shipping_orders': shipping_orders,
        'delivered_orders': delivered_orders,
        'cancelled_orders': cancelled_orders,
        'recent_orders': recent_orders,
        'monthly_revenue': monthly_revenue,
        'monthly_orders': monthly_orders,
        'weekly_revenue': weekly_revenue,
        'low_stock_products': low_stock_products,
        'unread_notifications': unread_notifications,
    }
    return render(request, 'administration/dashboard.html', context)


# ═══════════════════════════════════════════════════════════
#  ESPACE COMMERCIAL (pages dédiées)
# ═══════════════════════════════════════════════════════════

@commercial_required
def commercial_dashboard(request):
    """Tableau de bord dédié au commercial : commandes en attente à traiter."""
    pending_orders = Order.objects.filter(status='pending').order_by('-created')
    pending_count = pending_orders.count()
    unread_notifications = AdminNotification.objects.filter(
        recipient=request.user, is_read=False
    ).count()
    # Commandes envoyées au magasin (ce mois)
    from datetime import timedelta
    month_ago = timezone.now() - timedelta(days=30)
    sent_this_month = Order.objects.filter(
        status__in=['accepted', 'ready_for_delivery', 'assigned', 'shipping', 'delivered'],
        commercial_validated_at__gte=month_ago
    ).count()
    context = {
        'pending_orders': pending_orders[:10],
        'pending_count': pending_count,
        'unread_notifications': unread_notifications,
        'sent_this_month': sent_this_month,
    }
    return render(request, 'administration/commercial/dashboard.html', context)


@commercial_required
def commercial_order_list(request):
    """Liste des commandes en attente (uniquement pour le commercial)."""
    search = request.GET.get('q', '').strip()
    orders = Order.objects.filter(status='pending').select_related('user').order_by('-created')
    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(full_name__icontains=search) |
            Q(phone__icontains=search)
        )
    context = {
        'orders': orders,
        'search': search,
        'pending_count': orders.count(),
    }
    return render(request, 'administration/commercial/order_list.html', context)


@commercial_required
def commercial_order_detail(request, order_id):
    """Détail d'une commande pour le commercial. En attente = édition ; déjà traitée = lecture seule (historique)."""
    order = get_object_or_404(
        Order.objects.select_related('user', 'assigned_magasinier'),
        pk=order_id
    )
    # Autoriser : en attente (pending) OU déjà traitée par le commercial (envoyée au magasin ou annulée)
    can_edit = order.status == 'pending'
    can_view_processed = order.commercial_validated_at is not None or (order.status == 'cancelled' and order.cancel_reason)
    if not can_edit and not can_view_processed:
        messages.info(request, 'Cette commande n\'est pas accessible ici.')
        return _redirect_commercial(request, 'order_list')
    context = {
        'order': order,
        'commercial_validate_form': OrderCommercialValidateForm(initial={
            'facture_ok': order.facture_ok, 'bon_ok': order.bon_ok
        }),
        'commercial_cancel_form': OrderCommercialCancelForm(),
    }
    return render(request, 'administration/commercial/order_detail.html', context)


@commercial_required
def commercial_order_cancel(request, order_id):
    """Annuler la commande (espace commercial)."""
    if request.method != 'POST':
        return _redirect_commercial(request, 'order_detail', order_id=order_id)
    order = get_object_or_404(Order, pk=order_id)
    if order.status != 'pending':
        messages.error(request, 'Cette commande a déjà été traitée.')
        return _redirect_commercial(request, 'order_list')
    form = OrderCommercialCancelForm(request.POST)
    if form.is_valid():
        order.status = 'cancelled'
        order.cancel_reason = form.cleaned_data['cancel_reason'].strip()
        order.save()
        messages.success(request, f'Commande {order.order_number} annulée. Motif enregistré.')
    else:
        messages.error(request, 'Veuillez indiquer le motif d\'annulation.')
    return _redirect_commercial(request, 'order_list')


@commercial_required
def commercial_order_send_magasinier(request, order_id):
    """Valider et envoyer au magasinier (espace commercial)."""
    if request.method != 'POST':
        return _redirect_commercial(request, 'order_detail', order_id=order_id)
    order = get_object_or_404(Order, pk=order_id)
    if order.status != 'pending':
        messages.error(request, 'Cette commande a déjà été traitée.')
        return _redirect_commercial(request, 'order_list')
    form = OrderCommercialValidateForm(request.POST)
    if form.is_valid():
        magasinier = form.cleaned_data['assigned_magasinier']
        order.facture_ok = form.cleaned_data.get('facture_ok', False)
        order.bon_ok = form.cleaned_data.get('bon_ok', False)
        order.assigned_magasinier = magasinier
        order.status = 'accepted'
        order.commercial_validated_at = timezone.now()
        order.save()
        from django.urls import reverse
        order_url = reverse('magasinier:order_detail', args=[order.pk])
        AdminNotification.objects.create(
            recipient=magasinier,
            notification_type='order_sent_to_warehouse',
            title='Commande à préparer',
            message=f'La commande {order.order_number} de {order.full_name} vous a été assignée par le commercial.',
            link=order_url,
        )
        messages.success(request, f'Commande {order.order_number} validée et assignée au magasinier {magasinier.get_full_name() or magasinier.username}.')
    else:
        messages.error(request, 'Veuillez choisir un magasinier à qui assigner la commande.')
    return _redirect_commercial(request, 'order_list')


@commercial_required
def commercial_history(request):
    """Historique des commandes traitées par le commercial (envoyées au magasin ou annulées)."""
    # Commandes validées et envoyées au magasin
    sent = Order.objects.filter(commercial_validated_at__isnull=False).select_related('user', 'assigned_magasinier')
    # Commandes annulées par le commercial (avec motif)
    cancelled = Order.objects.filter(status='cancelled').exclude(cancel_reason='').select_related('user')
    # Union et tri par date de mise à jour (pour envoyées) ou created (pour annulées)
    status_filter = request.GET.get('status', '')
    if status_filter == 'sent':
        orders = sent.order_by('-commercial_validated_at')
    elif status_filter == 'cancelled':
        orders = cancelled.order_by('-updated')
    else:
        orders = Order.objects.filter(
            Q(commercial_validated_at__isnull=False) | Q(status='cancelled', cancel_reason__gt='')
        ).select_related('user', 'assigned_magasinier').order_by('-updated')
    search = request.GET.get('q', '').strip()
    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(full_name__icontains=search) |
            Q(phone__icontains=search)
        )
    context = {
        'orders': orders[:100],
        'status_filter': status_filter,
        'search': search,
    }
    return render(request, 'administration/commercial/history.html', context)


# ═══════════════════════════════════════════════════════════
#  ESPACE MAGASINIER (pages dédiées)
# ═══════════════════════════════════════════════════════════

@magasinier_required
def magasinier_dashboard(request):
    """Tableau de bord dédié au magasinier : commandes assignées à lui."""
    orders_to_prepare = Order.objects.filter(
        assigned_magasinier=request.user,
        status__in=['accepted', 'ready_for_delivery']
    ).order_by('-created')
    count = orders_to_prepare.count()
    unread_notifications = AdminNotification.objects.filter(
        recipient=request.user, is_read=False
    ).count()
    context = {
        'orders_to_prepare': orders_to_prepare[:10],
        'count': count,
        'unread_notifications': unread_notifications,
    }
    return render(request, 'administration/magasinier/dashboard.html', context)


@magasinier_required
def magasinier_order_list(request):
    """Liste des commandes assignées au magasinier."""
    search = request.GET.get('q', '').strip()
    orders = Order.objects.filter(
        assigned_magasinier=request.user,
        status__in=['accepted', 'ready_for_delivery']
    ).select_related('user').order_by('-created')
    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(full_name__icontains=search) |
            Q(phone__icontains=search)
        )
    context = {
        'orders': orders,
        'search': search,
        'count': orders.count(),
    }
    return render(request, 'administration/magasinier/order_list.html', context)


@magasinier_required
def magasinier_order_detail(request, order_id):
    """Détail d'une commande pour le magasinier. À préparer = édition ; déjà préparée = lecture seule (historique)."""
    order = get_object_or_404(
        Order.objects.select_related('user', 'delivery_person'),
        pk=order_id
    )
    if order.assigned_magasinier_id != request.user.id:
        messages.error(request, 'Cette commande ne vous a pas été assignée.')
        return _redirect_magasinier(request, 'order_list')
    # Autoriser : à préparer (accepted / ready_for_delivery) OU déjà préparée par ce magasinier (fourni_ok)
    can_edit = order.status in ('accepted', 'ready_for_delivery')
    can_view_processed = order.fourni_ok
    if not can_edit and not can_view_processed:
        messages.info(request, 'Cette commande n\'est pas accessible ici.')
        return _redirect_magasinier(request, 'order_list')
    context = {
        'order': order,
        'magasinier_form': OrderMagasinierForm(initial={
            'facture_ok_magasinier': order.facture_ok_magasinier,
            'bon_ok_magasinier': order.bon_ok_magasinier,
            'fourni_ok': order.fourni_ok
        }),
    }
    return render(request, 'administration/magasinier/order_detail.html', context)


@magasinier_required
def magasinier_order_process(request, order_id):
    """Traiter la commande : fourni + assigner livreur ou page livreur (espace magasinier)."""
    if request.method != 'POST':
        return _redirect_magasinier(request, 'order_detail', order_id=order_id)
    order = get_object_or_404(Order, pk=order_id)
    if order.assigned_magasinier_id != request.user.id:
        messages.error(request, 'Cette commande ne vous a pas été assignée.')
        return _redirect_magasinier(request, 'order_list')
    if order.status not in ('accepted', 'ready_for_delivery'):
        messages.error(request, 'Cette commande n\'est plus en attente.')
        return _redirect_magasinier(request, 'order_list')
    form = OrderMagasinierForm(request.POST)
    if not form.is_valid() or not form.cleaned_data.get('fourni_ok'):
        messages.error(request, 'Veuillez cocher "Fourni" et choisir une action.')
        return _redirect_magasinier(request, 'order_detail', order_id=order_id)
    action = form.cleaned_data.get('action')
    order.facture_ok_magasinier = form.cleaned_data.get('facture_ok_magasinier', False)
    order.bon_ok_magasinier = form.cleaned_data.get('bon_ok_magasinier', False)
    order.fourni_ok = True
    order.fourni_at = timezone.now()
    if action == 'assign':
        delivery_person = form.cleaned_data.get('delivery_person')
        if not delivery_person:
            messages.error(request, 'Veuillez sélectionner un livreur.')
            return _redirect_magasinier(request, 'order_detail', order_id=order_id)
        order.delivery_person = delivery_person
        order.status = 'assigned'
        order.delivery_accepted = False
        order.save()
        DeliveryNotification.objects.create(
            recipient=delivery_person,
            order=order,
            notification_type='new_assignment',
            title='Nouvelle commande assignée',
            message=f'La commande {order.order_number} de {order.full_name} ({order.commune}) vous a été assignée.'
        )
        messages.success(request, f'Commande {order.order_number} fournie et assignée à {delivery_person.get_full_name() or delivery_person.username}.')
    elif action == 'ready':
        order.delivery_person = None
        order.status = 'ready_for_delivery'
        order.save()
        messages.success(request, f'Commande {order.order_number} marquée comme fournie et mise sur la page livreur.')
    else:
        messages.error(request, 'Choisissez "Assigner à un livreur" ou "Mettre sur la page livreur".')
        return _redirect_magasinier(request, 'order_detail', order_id=order_id)
    return _redirect_magasinier(request, 'order_list')


@magasinier_required
def magasinier_history(request):
    """Historique des commandes préparées par le magasinier (fourni + assigné ou mise page livreur)."""
    orders = Order.objects.filter(
        assigned_magasinier=request.user,
        fourni_ok=True
    ).select_related('user', 'delivery_person').order_by('-fourni_at', '-updated')
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)
    search = request.GET.get('q', '').strip()
    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(full_name__icontains=search) |
            Q(phone__icontains=search)
        )
    context = {
        'orders': orders[:100],
        'status_filter': status_filter,
        'search': search,
    }
    return render(request, 'administration/magasinier/history.html', context)


# ═══════════════════════════════════════════════════════════
#  GESTION DES COMPTES UTILISATEURS
# ═══════════════════════════════════════════════════════════

@admin_required
def user_list(request):
    """Liste de tous les utilisateurs (clients)."""
    role_filter = request.GET.get('role', '')
    status_filter = request.GET.get('status', '')
    search = request.GET.get('q', '').strip()

    users = User.objects.select_related('profile').all()

    if role_filter:
        users = users.filter(profile__role=role_filter)
    if status_filter == 'active':
        users = users.filter(is_active=True)
    elif status_filter == 'blocked':
        users = users.filter(is_active=False)
    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )

    context = {
        'users': users,
        'role_filter': role_filter,
        'status_filter': status_filter,
        'search': search,
    }
    return render(request, 'administration/users/list.html', context)


@admin_required
def user_detail(request, user_id):
    """Fiche client : voir, modifier les infos, suivre commandes et favoris."""
    user_obj = get_object_or_404(User.objects.select_related('profile'), pk=user_id)
    orders = Order.objects.filter(user=user_obj).order_by('-created')
    total_spent = orders.filter(status='delivered').aggregate(t=Sum('total'))['t'] or 0
    favorites = Favorite.objects.filter(user=user_obj).select_related('product', 'product__category').order_by('-created')

    context = {
        'user_obj': user_obj,
        'orders': orders[:20],
        'total_orders': orders.count(),
        'total_spent': total_spent,
        'favorites': favorites,
    }
    return render(request, 'administration/users/detail.html', context)


@admin_required
def user_create(request):
    """Créer un nouvel utilisateur."""
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_staff = form.cleaned_data.get('is_staff', False)
            user.is_active = form.cleaned_data.get('is_active', True)
            user.save()
            # Mettre à jour le profil
            profile = user.profile
            profile.role = form.cleaned_data.get('role', 'client')
            profile.phone = form.cleaned_data.get('phone', '')
            profile.save()

            messages.success(request, f'Utilisateur {user.username} créé avec succès.')
            return redirect('administration:user_list')
    else:
        form = UserCreateForm()

    return render(request, 'administration/users/form.html', {
        'form': form, 'title': 'Créer un utilisateur', 'is_edit': False
    })


@admin_required
def user_edit(request, user_id):
    """Modifier un utilisateur."""
    user_obj = get_object_or_404(User, pk=user_id)

    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user_obj)
        if form.is_valid():
            user = form.save()
            # Mettre à jour le profil
            profile = user.profile
            profile.role = form.cleaned_data.get('role', profile.role)
            profile.phone = form.cleaned_data.get('phone', profile.phone)
            profile.address = form.cleaned_data.get('address', profile.address)
            profile.commune = form.cleaned_data.get('commune', profile.commune)
            profile.quartier = form.cleaned_data.get('quartier', profile.quartier)
            profile.city = form.cleaned_data.get('city', profile.city)
            profile.save()

            messages.success(request, f'Utilisateur {user.username} mis à jour.')
            return redirect('administration:user_detail', user_id=user.pk)
    else:
        profile = user_obj.profile
        form = UserEditForm(
            instance=user_obj,
            initial={
                'role': profile.role,
                'phone': profile.phone,
                'address': profile.address,
                'commune': profile.commune,
                'quartier': profile.quartier,
                'city': profile.city,
            }
        )

    return render(request, 'administration/users/form.html', {
        'form': form, 'user_obj': user_obj,
        'title': f'Modifier {user_obj.username}', 'is_edit': True
    })


@admin_required
def user_toggle_active(request, user_id):
    """Bloquer / Débloquer un utilisateur."""
    if request.method != 'POST':
        return redirect('administration:user_list')

    user_obj = get_object_or_404(User, pk=user_id)
    # Ne pas se bloquer soi-même
    if user_obj == request.user:
        messages.error(request, 'Vous ne pouvez pas vous bloquer vous-même.')
        return redirect('administration:user_detail', user_id=user_id)

    user_obj.is_active = not user_obj.is_active
    user_obj.save()

    status = 'activé' if user_obj.is_active else 'bloqué'
    messages.success(request, f'Le compte de {user_obj.username} a été {status}.')
    return redirect('administration:user_detail', user_id=user_id)


# ═══════════════════════════════════════════════════════════
#  GESTION DES PRODUITS
# ═══════════════════════════════════════════════════════════

@admin_required
def product_list(request):
    """Liste des produits."""
    category_filter = request.GET.get('category', '')
    status_filter = request.GET.get('status', '')
    search = request.GET.get('q', '').strip()

    products = Product.objects.select_related('category').all()

    if category_filter:
        products = products.filter(category__slug=category_filter)
    if status_filter == 'available':
        products = products.filter(available=True)
    elif status_filter == 'unavailable':
        products = products.filter(available=False)
    elif status_filter == 'low_stock':
        products = products.filter(stock__lt=5)
    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(description__icontains=search)
        )

    categories = Category.objects.all()

    context = {
        'products': products,
        'categories': categories,
        'category_filter': category_filter,
        'status_filter': status_filter,
        'search': search,
    }
    return render(request, 'administration/products/list.html', context)


@admin_required
def product_create(request):
    """Ajouter un produit."""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            if not product.slug:
                product.slug = slugify(product.name)
            product.save()
            messages.success(request, f'Produit "{product.name}" créé avec succès.')
            return redirect('administration:product_list')
    else:
        form = ProductForm()

    return render(request, 'administration/products/form.html', {
        'form': form, 'title': 'Ajouter un produit', 'is_edit': False
    })


@admin_required
def product_edit(request, product_id):
    """Modifier un produit."""
    product = get_object_or_404(Product, pk=product_id)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'Produit "{product.name}" mis à jour.')
            return redirect('administration:product_list')
    else:
        form = ProductForm(instance=product)

    return render(request, 'administration/products/form.html', {
        'form': form, 'product': product,
        'title': f'Modifier "{product.name}"', 'is_edit': True
    })


@admin_required
def product_delete(request, product_id):
    """Supprimer un produit."""
    if request.method != 'POST':
        return redirect('administration:product_list')

    product = get_object_or_404(Product, pk=product_id)
    name = product.name
    product.delete()
    messages.success(request, f'Produit "{name}" supprimé.')
    return redirect('administration:product_list')


@admin_required
def product_toggle(request, product_id):
    """Activer/désactiver un produit."""
    if request.method != 'POST':
        return redirect('administration:product_list')

    product = get_object_or_404(Product, pk=product_id)
    product.available = not product.available
    product.save()

    status = 'activé' if product.available else 'désactivé'
    messages.success(request, f'Produit "{product.name}" {status}.')
    return redirect('administration:product_list')


# ─── Catégories ────────────────────────────────────────────

@admin_required
def category_list(request):
    """Liste des catégories."""
    categories = Category.objects.annotate(
        product_count_val=Count('products')
    )
    return render(request, 'administration/products/category_list.html', {
        'categories': categories
    })


@admin_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            cat = form.save(commit=False)
            if not cat.slug:
                cat.slug = slugify(cat.name)
            cat.save()
            messages.success(request, f'Catégorie "{cat.name}" créée.')
            return redirect('administration:category_list')
    else:
        form = CategoryForm()
    return render(request, 'administration/products/category_form.html', {
        'form': form, 'title': 'Ajouter une catégorie', 'is_edit': False
    })


@admin_required
def category_edit(request, category_id):
    cat = get_object_or_404(Category, pk=category_id)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=cat)
        if form.is_valid():
            form.save()
            messages.success(request, f'Catégorie "{cat.name}" mise à jour.')
            return redirect('administration:category_list')
    else:
        form = CategoryForm(instance=cat)
    return render(request, 'administration/products/category_form.html', {
        'form': form, 'category': cat,
        'title': f'Modifier "{cat.name}"', 'is_edit': True
    })


@admin_required
def category_delete(request, category_id):
    if request.method != 'POST':
        return redirect('administration:category_list')
    cat = get_object_or_404(Category, pk=category_id)
    name = cat.name
    cat.delete()
    messages.success(request, f'Catégorie "{name}" supprimée.')
    return redirect('administration:category_list')


# ═══════════════════════════════════════════════════════════
#  GESTION DES COMMANDES
# ═══════════════════════════════════════════════════════════

def _order_list_queryset(request):
    """Filtre les commandes selon le rôle : commercial (pending), magasinier (uniquement celles qui lui sont assignées), admin (toutes)."""
    user = request.user
    orders = Order.objects.select_related('user', 'delivery_person', 'assigned_magasinier').all()
    if user.is_superuser or user.is_staff:
        return orders
    if hasattr(user, 'profile'):
        if user.profile.is_commercial:
            return orders.filter(status='pending')
        if user.profile.is_magasinier:
            # Le magasinier ne voit que les commandes que le commercial lui a assignées
            return orders.filter(assigned_magasinier=user, status__in=['accepted', 'ready_for_delivery'])
    return orders.none()


@back_office_required
def order_list(request):
    """Liste des commandes (filtrée selon rôle : commercial / magasinier / admin)."""
    status_filter = request.GET.get('status', '')
    search = request.GET.get('q', '').strip()
    user_id_filter = request.GET.get('user_id', '').strip()

    orders = _order_list_queryset(request)

    if user_id_filter:
        try:
            orders = orders.filter(user_id=int(user_id_filter))
        except ValueError:
            pass
    if status_filter:
        orders = orders.filter(status=status_filter)
    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(full_name__icontains=search) |
            Q(phone__icontains=search)
        )

    # Statistiques selon le rôle
    base_qs = _order_list_queryset(request)
    stats = {
        'total': base_qs.count(),
        'pending': base_qs.filter(status='pending').count(),
        'accepted': base_qs.filter(status='accepted').count(),
        'ready_for_delivery': base_qs.filter(status='ready_for_delivery').count(),
        'shipping': base_qs.filter(status='shipping').count(),
        'delivered': base_qs.filter(status='delivered').count(),
    }

    context = {
        'orders': orders,
        'status_filter': status_filter,
        'search': search,
        'user_id_filter': user_id_filter,
        'stats': stats,
        'is_commercial': hasattr(request.user, 'profile') and request.user.profile.is_commercial,
        'is_magasinier': hasattr(request.user, 'profile') and request.user.profile.is_magasinier,
    }
    return render(request, 'administration/orders/list.html', context)


@back_office_required
def order_detail(request, order_id):
    """Détail d'une commande (avec actions commercial / magasinier selon statut)."""
    order = get_object_or_404(
        Order.objects.select_related('user', 'delivery_person', 'assigned_magasinier'),
        pk=order_id
    )
    is_admin = request.user.is_superuser or request.user.is_staff
    is_commercial = hasattr(request.user, 'profile') and request.user.profile.is_commercial
    is_magasinier = hasattr(request.user, 'profile') and request.user.profile.is_magasinier

    # Le magasinier ne peut accéder qu'aux commandes que le commercial lui a assignées
    if is_magasinier and not is_admin:
        if order.assigned_magasinier_id != request.user.id:
            messages.error(request, 'Cette commande ne vous a pas été assignée.')
            return redirect('administration:order_list')

    livreurs = User.objects.filter(profile__role='livreur', is_active=True)
    context = {
        'order': order,
        'livreurs': livreurs,
        'assign_form': OrderAssignForm(),
        'status_form': OrderStatusForm(initial={'status': order.status}),
        'commercial_validate_form': OrderCommercialValidateForm(initial={
            'facture_ok': order.facture_ok, 'bon_ok': order.bon_ok
        }),
        'commercial_cancel_form': OrderCommercialCancelForm(),
        'magasinier_form': OrderMagasinierForm(initial={
            'facture_ok_magasinier': order.facture_ok_magasinier,
            'bon_ok_magasinier': order.bon_ok_magasinier,
            'fourni_ok': order.fourni_ok
        }),
        'is_commercial': is_commercial,
        'is_magasinier': is_magasinier,
        'is_admin': is_admin,
    }
    return render(request, 'administration/orders/detail.html', context)


@back_office_required
def order_assign(request, order_id):
    """Assigner une commande à un livreur (admin ou magasinier, commande acceptée ou prête)."""
    if request.method != 'POST':
        return redirect('administration:order_detail', order_id=order_id)

    order = get_object_or_404(Order, pk=order_id)
    if order.status not in ('accepted', 'ready_for_delivery'):
        messages.error(request, 'Seules les commandes envoyées au magasin ou prêtes peuvent être assignées.')
        return redirect('administration:order_detail', order_id=order_id)

    is_magasinier = hasattr(request.user, 'profile') and request.user.profile.is_magasinier
    if not (request.user.is_superuser or request.user.is_staff or is_magasinier):
        messages.error(request, 'Seul le magasinier ou l\'admin peut assigner un livreur.')
        return redirect('administration:order_detail', order_id=order_id)

    form = OrderAssignForm(request.POST)
    if form.is_valid():
        delivery_person = form.cleaned_data['delivery_person']
        order.delivery_person = delivery_person
        order.status = 'assigned'
        order.delivery_accepted = False
        order.save()

        DeliveryNotification.objects.create(
            recipient=delivery_person,
            order=order,
            notification_type='new_assignment',
            title='Nouvelle commande assignée',
            message=f'La commande {order.order_number} de {order.full_name} '
                    f'({order.commune}) vous a été assignée.'
        )
        messages.success(
            request,
            f'Commande {order.order_number} assignée à {delivery_person.get_full_name() or delivery_person.username}.'
        )
    else:
        messages.error(request, 'Veuillez sélectionner un livreur.')

    return redirect('administration:order_detail', order_id=order_id)


@back_office_required
def order_cancel_commercial(request, order_id):
    """Commercial : annuler la commande avec un motif (produit indisponible, etc.)."""
    if request.method != 'POST':
        return redirect('administration:order_detail', order_id=order_id)

    order = get_object_or_404(Order, pk=order_id)
    if order.status != 'pending':
        messages.error(request, 'Seules les commandes en attente peuvent être annulées par le commercial.')
        return redirect('administration:order_detail', order_id=order_id)

    is_commercial = hasattr(request.user, 'profile') and request.user.profile.is_commercial
    if not (request.user.is_superuser or request.user.is_staff or is_commercial):
        messages.error(request, 'Action réservée au commercial.')
        return redirect('administration:order_detail', order_id=order_id)

    form = OrderCommercialCancelForm(request.POST)
    if form.is_valid():
        order.status = 'cancelled'
        order.cancel_reason = form.cleaned_data['cancel_reason'].strip()
        order.save()
        messages.success(request, f'Commande {order.order_number} annulée. Motif enregistré.')
    else:
        messages.error(request, 'Veuillez indiquer le motif d\'annulation.')
    return redirect('administration:order_detail', order_id=order_id)


@back_office_required
def order_validate_send_magasinier(request, order_id):
    """Commercial : valider la commande (facture/bon) et envoyer au magasinier."""
    if request.method != 'POST':
        return redirect('administration:order_detail', order_id=order_id)

    order = get_object_or_404(Order, pk=order_id)
    if order.status != 'pending':
        messages.error(request, 'Cette commande a déjà été traitée.')
        return redirect('administration:order_detail', order_id=order_id)

    is_commercial = hasattr(request.user, 'profile') and request.user.profile.is_commercial
    if not (request.user.is_superuser or request.user.is_staff or is_commercial):
        messages.error(request, 'Action réservée au commercial.')
        return redirect('administration:order_detail', order_id=order_id)

    form = OrderCommercialValidateForm(request.POST)
    if form.is_valid():
        magasinier = form.cleaned_data['assigned_magasinier']
        order.facture_ok = form.cleaned_data.get('facture_ok', False)
        order.bon_ok = form.cleaned_data.get('bon_ok', False)
        order.assigned_magasinier = magasinier
        order.status = 'accepted'
        order.commercial_validated_at = timezone.now()
        order.save()

        # Notifier uniquement le magasinier assigné (lien vers son espace magasinier)
        from django.urls import reverse
        order_url = reverse('magasinier:order_detail', args=[order.pk])
        AdminNotification.objects.create(
            recipient=magasinier,
            notification_type='order_sent_to_warehouse',
            title='Commande à préparer',
            message=f'La commande {order.order_number} de {order.full_name} vous a été assignée par le commercial.',
            link=order_url,
        )
        messages.success(request, f'Commande {order.order_number} validée et assignée au magasinier {magasinier.get_full_name() or magasinier.username}.')
    else:
        messages.error(request, 'Veuillez choisir un magasinier à qui assigner la commande.')
    return redirect('administration:order_detail', order_id=order_id)


@back_office_required
def order_magasinier_assign_or_ready(request, order_id):
    """Magasinier : confirmer fourni puis assigner à un livreur ou mettre sur la page livreur."""
    if request.method != 'POST':
        return redirect('administration:order_detail', order_id=order_id)

    order = get_object_or_404(Order, pk=order_id)
    if order.status not in ('accepted', 'ready_for_delivery'):
        messages.error(request, 'Cette commande n\'est pas en attente de préparation magasin.')
        return redirect('administration:order_detail', order_id=order_id)

    is_magasinier = hasattr(request.user, 'profile') and request.user.profile.is_magasinier
    if not (request.user.is_superuser or request.user.is_staff or is_magasinier):
        messages.error(request, 'Action réservée au magasinier.')
        return redirect('administration:order_detail', order_id=order_id)

    form = OrderMagasinierForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Veuillez cocher "Fourni" et choisir une action.')
        return redirect('administration:order_detail', order_id=order_id)

    if not form.cleaned_data.get('fourni_ok'):
        messages.error(request, 'Veuillez confirmer que la commande a été fournie par le magasin.')
        return redirect('administration:order_detail', order_id=order_id)

    action = form.cleaned_data.get('action')
    order.facture_ok_magasinier = form.cleaned_data.get('facture_ok_magasinier', False)
    order.bon_ok_magasinier = form.cleaned_data.get('bon_ok_magasinier', False)
    order.fourni_ok = True
    order.fourni_at = timezone.now()

    if action == 'assign':
        delivery_person = form.cleaned_data.get('delivery_person')
        if not delivery_person:
            messages.error(request, 'Veuillez sélectionner un livreur.')
            return redirect('administration:order_detail', order_id=order_id)
        order.delivery_person = delivery_person
        order.status = 'assigned'
        order.delivery_accepted = False
        order.save()
        DeliveryNotification.objects.create(
            recipient=delivery_person,
            order=order,
            notification_type='new_assignment',
            title='Nouvelle commande assignée',
            message=f'La commande {order.order_number} de {order.full_name} ({order.commune}) vous a été assignée.'
        )
        messages.success(request, f'Commande {order.order_number} fournie et assignée à {delivery_person.get_full_name() or delivery_person.username}.')
    elif action == 'ready':
        order.delivery_person = None
        order.status = 'ready_for_delivery'
        order.save()
        messages.success(request, f'Commande {order.order_number} marquée comme fournie et mise sur la page livreur.')
    else:
        messages.error(request, 'Choisissez "Assigner à un livreur" ou "Mettre sur la page livreur".')
        return redirect('administration:order_detail', order_id=order_id)

    return redirect('administration:order_detail', order_id=order_id)


@admin_required
def order_status(request, order_id):
    """Changer le statut d'une commande."""
    if request.method != 'POST':
        return redirect('administration:order_detail', order_id=order_id)

    order = get_object_or_404(Order, pk=order_id)
    form = OrderStatusForm(request.POST)

    if form.is_valid():
        new_status = form.cleaned_data['status']
        old_status = order.status
        order.status = new_status

        if new_status == 'delivered' and not order.delivered_at:
            order.delivered_at = timezone.now()

        order.save()
        messages.success(
            request,
            f'Statut de la commande {order.order_number} changé de '
            f'"{dict(Order.STATUS_CHOICES).get(old_status)}" à '
            f'"{dict(Order.STATUS_CHOICES).get(new_status)}".'
        )

    return redirect('administration:order_detail', order_id=order_id)


# ═══════════════════════════════════════════════════════════
#  GESTION DES VENTES
# ═══════════════════════════════════════════════════════════

@admin_required
def sales_dashboard(request):
    """Tableau de bord des ventes avec historique."""
    today = timezone.now()
    thirty_days_ago = today - timedelta(days=30)
    seven_days_ago = today - timedelta(days=7)

    # Toutes les ventes (commandes livrées)
    delivered_orders = Order.objects.filter(status='delivered')

    total_revenue = delivered_orders.aggregate(t=Sum('total'))['t'] or 0
    total_delivered = delivered_orders.count()

    monthly_revenue = delivered_orders.filter(
        delivered_at__gte=thirty_days_ago
    ).aggregate(t=Sum('total'))['t'] or 0
    monthly_count = delivered_orders.filter(
        delivered_at__gte=thirty_days_ago
    ).count()

    weekly_revenue = delivered_orders.filter(
        delivered_at__gte=seven_days_ago
    ).aggregate(t=Sum('total'))['t'] or 0
    weekly_count = delivered_orders.filter(
        delivered_at__gte=seven_days_ago
    ).count()

    # Panier moyen
    avg_basket = total_revenue / total_delivered if total_delivered > 0 else 0

    # Top 10 produits vendus
    top_products = OrderItem.objects.filter(
        order__status='delivered'
    ).values(
        'product__name', 'product__id'
    ).annotate(
        total_qty=Sum('quantity'),
        total_amount=Sum(F('price') * F('quantity'))
    ).order_by('-total_qty')[:10]

    # Historique complet des ventes
    period = request.GET.get('period', 'all')
    sales = delivered_orders

    if period == 'week':
        sales = sales.filter(delivered_at__gte=seven_days_ago)
    elif period == 'month':
        sales = sales.filter(delivered_at__gte=thirty_days_ago)

    context = {
        'total_revenue': total_revenue,
        'total_delivered': total_delivered,
        'monthly_revenue': monthly_revenue,
        'monthly_count': monthly_count,
        'weekly_revenue': weekly_revenue,
        'weekly_count': weekly_count,
        'avg_basket': avg_basket,
        'top_products': top_products,
        'sales': sales[:50],
        'period': period,
    }
    return render(request, 'administration/sales/dashboard.html', context)


# ═══════════════════════════════════════════════════════════
#  GESTION DU PERSONNEL (Livreurs)
# ═══════════════════════════════════════════════════════════

@admin_required
def personnel_list(request):
    """Liste des livreurs/personnel."""
    search = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')

    personnel = User.objects.filter(
        profile__role='livreur'
    ).select_related('profile')

    if status_filter == 'active':
        personnel = personnel.filter(is_active=True)
    elif status_filter == 'inactive':
        personnel = personnel.filter(is_active=False)
    if search:
        personnel = personnel.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )

    # Ajouter des stats pour chaque livreur
    personnel_with_stats = []
    for p in personnel:
        delivered = Order.objects.filter(delivery_person=p, status='delivered').count()
        in_progress = Order.objects.filter(
            delivery_person=p, status__in=['assigned', 'shipping']
        ).count()
        personnel_with_stats.append({
            'user': p,
            'delivered': delivered,
            'in_progress': in_progress,
        })

    context = {
        'personnel': personnel_with_stats,
        'search': search,
        'status_filter': status_filter,
    }
    return render(request, 'administration/personnel/list.html', context)


@admin_required
def personnel_create(request):
    """Créer un compte livreur."""
    if request.method == 'POST':
        form = PersonnelCreateForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.save()
            # Configurer le profil en tant que livreur
            profile = user.profile
            profile.role = 'livreur'
            profile.phone = form.cleaned_data.get('phone', '')
            profile.address = form.cleaned_data.get('address', '')
            profile.commune = form.cleaned_data.get('commune', '')
            profile.city = form.cleaned_data.get('city', '')
            profile.save()

            messages.success(request, f'Livreur {user.get_full_name() or user.username} créé avec succès.')
            return redirect('administration:personnel_list')
    else:
        form = PersonnelCreateForm()

    return render(request, 'administration/personnel/form.html', {
        'form': form, 'title': 'Créer un livreur', 'is_edit': False
    })


@admin_required
def personnel_edit(request, user_id):
    """Modifier un livreur."""
    user_obj = get_object_or_404(User, pk=user_id, profile__role='livreur')

    if request.method == 'POST':
        form = PersonnelEditForm(request.POST, instance=user_obj)
        if form.is_valid():
            user = form.save()
            profile = user.profile
            profile.phone = form.cleaned_data.get('phone', profile.phone)
            profile.address = form.cleaned_data.get('address', profile.address)
            profile.commune = form.cleaned_data.get('commune', profile.commune)
            profile.city = form.cleaned_data.get('city', profile.city)
            profile.save()

            messages.success(request, f'Livreur {user.get_full_name() or user.username} mis à jour.')
            return redirect('administration:personnel_list')
    else:
        profile = user_obj.profile
        form = PersonnelEditForm(
            instance=user_obj,
            initial={
                'phone': profile.phone,
                'address': profile.address,
                'commune': profile.commune,
                'city': profile.city,
            }
        )

    return render(request, 'administration/personnel/form.html', {
        'form': form, 'user_obj': user_obj,
        'title': f'Modifier {user_obj.get_full_name() or user_obj.username}', 'is_edit': True
    })


@admin_required
def personnel_toggle(request, user_id):
    """Activer/désactiver un livreur."""
    if request.method != 'POST':
        return redirect('administration:personnel_list')

    user_obj = get_object_or_404(User, pk=user_id, profile__role='livreur')
    user_obj.is_active = not user_obj.is_active
    user_obj.save()

    status = 'activé' if user_obj.is_active else 'désactivé'
    messages.success(request, f'Le compte de {user_obj.username} a été {status}.')
    return redirect('administration:personnel_list')


# ═══════════════════════════════════════════════════════════
#  NOTIFICATIONS INTERNES
# ═══════════════════════════════════════════════════════════

@back_office_required
def notification_list(request):
    """Liste des notifications internes (admin, commercial, magasinier)."""
    notifications = AdminNotification.objects.filter(
        Q(recipient=request.user) | Q(recipient__isnull=True)
    )
    # Marquer comme lues
    notifications.filter(is_read=False).update(is_read=True)

    return render(request, 'administration/notifications.html', {
        'notifications': notifications[:50]
    })


# ═══════════════════════════════════════════════════════════
#  EXPORTS PDF / EXCEL (CSV)
# ═══════════════════════════════════════════════════════════

@admin_required
def export_orders_csv(request):
    """Exporter les commandes en CSV (compatible Excel)."""
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="commandes_fat.csv"'
    response.write('\ufeff')  # BOM UTF-8 pour Excel

    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'N° Commande', 'Date', 'Client', 'Téléphone', 'Adresse',
        'Commune', 'Ville', 'Statut', 'Livreur', 'Total (FCFA)'
    ])

    status_filter = request.GET.get('status', '')
    orders = Order.objects.all()
    if status_filter:
        orders = orders.filter(status=status_filter)

    for order in orders:
        livreur_name = ''
        if order.delivery_person:
            livreur_name = order.delivery_person.get_full_name() or order.delivery_person.username

        writer.writerow([
            order.order_number,
            order.created.strftime('%d/%m/%Y %H:%M'),
            order.full_name,
            order.phone,
            order.address,
            order.commune,
            order.city,
            dict(Order.STATUS_CHOICES).get(order.status, order.status),
            livreur_name,
            str(order.total),
        ])

    return response


@admin_required
def export_sales_csv(request):
    """Exporter l'historique des ventes en CSV."""
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="ventes_fat.csv"'
    response.write('\ufeff')

    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'N° Commande', 'Date commande', 'Date livraison', 'Client',
        'Téléphone', 'Commune', 'Ville', 'Livreur', 'Total (FCFA)'
    ])

    orders = Order.objects.filter(status='delivered')

    for order in orders:
        livreur_name = ''
        if order.delivery_person:
            livreur_name = order.delivery_person.get_full_name() or order.delivery_person.username

        writer.writerow([
            order.order_number,
            order.created.strftime('%d/%m/%Y %H:%M'),
            order.delivered_at.strftime('%d/%m/%Y %H:%M') if order.delivered_at else '-',
            order.full_name,
            order.phone,
            order.commune,
            order.city,
            livreur_name,
            str(order.total),
        ])

    return response
