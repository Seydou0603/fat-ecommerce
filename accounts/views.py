from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileForm
from orders.models import Order
from products.models import Favorite


def register(request):
    if request.user.is_authenticated:
        return redirect('core:home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Le profil est créé automatiquement via signal avec role='client'
            login(request, user, backend='accounts.backends.PhoneAuthBackend')
            messages.success(request, 'Compte créé avec succès ! Bienvenue chez FAT.')
            return redirect('core:home')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        # Rediriger les livreurs vers leur espace dédié
        if hasattr(request.user, 'profile') and request.user.profile.is_livreur:
            return redirect('delivery:dashboard')
        return redirect('core:home')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data.get('phone')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=phone, password=password)
            if user is not None:
                # Bloquer les livreurs sur le login du site de vente
                if hasattr(user, 'profile') and user.profile.is_livreur:
                    messages.error(
                        request,
                        'Ce compte est un compte livreur. '
                        'Veuillez vous connecter sur l\'espace livraison.'
                    )
                    return redirect('delivery:login')

                login(request, user, backend='accounts.backends.PhoneAuthBackend')
                next_url = request.GET.get('next', 'core:home')
                # Éviter les redirections ouvertes : refuser les URLs absolues
                if next_url.startswith('//') or '://' in next_url:
                    next_url = 'core:home'
                messages.success(request, f'Bienvenue, {user.first_name or user.username} !')
                return redirect(next_url)
            else:
                messages.error(request, 'Numéro de téléphone ou mot de passe incorrect.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('core:home')


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            profile = form.save()
            request.user.first_name = form.cleaned_data.get('first_name', '')
            request.user.last_name = form.cleaned_data.get('last_name', '')
            request.user.email = form.cleaned_data.get('email', '')
            request.user.save()
            messages.success(request, 'Profil mis à jour avec succès !')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(
            instance=request.user.profile,
            initial={
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
            }
        )

    recent_orders = Order.objects.filter(user=request.user).prefetch_related('items__product')[:5]
    favorites = Favorite.objects.filter(user=request.user).select_related('product', 'product__category')[:6]

    return render(request, 'accounts/profile.html', {
        'form': form,
        'recent_orders': recent_orders,
        'favorites': favorites,
    })


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'accounts/order_history.html', {'orders': orders})
