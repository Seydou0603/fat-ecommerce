from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings as django_settings
from products.models import Category, Product, Favorite
from .forms import ContactForm
from .models import SiteSettings, ContactMessage


# ═══════════════════════════════════════════════════════════
#  PAGES D'ERREUR
# ═══════════════════════════════════════════════════════════

def error_400(request, exception=None):
    return render(request, '400.html', status=400)


def error_403(request, exception=None):
    return render(request, '403.html', status=403)


def error_404(request, exception=None):
    return render(request, '404.html', status=404)


def error_500(request):
    return render(request, '500.html', status=500)


def error_503(request):
    return render(request, '503.html', status=503)


def csrf_failure(request, reason=''):
    return render(request, '403_csrf.html', status=403)


def home(request):
    from products.context_processors import categories_with_products
    categories = categories_with_products()[:6]
    featured_products = Product.objects.filter(available=True, featured=True)[:8]
    latest_products = Product.objects.filter(available=True).order_by('-created')[:8]

    user_favorites = []
    if request.user.is_authenticated:
        user_favorites = list(
            Favorite.objects.filter(user=request.user).values_list('product_id', flat=True)
        )

    context = {
        'categories': categories,
        'featured_products': featured_products,
        'latest_products': latest_products,
        'user_favorites': user_favorites,
    }
    return render(request, 'core/home.html', context)


def about(request):
    return render(request, 'core/about.html')


def contact(request):
    initial = {}
    if request.user.is_authenticated:
        initial['name'] = request.user.get_full_name() or request.user.username
        initial['email'] = request.user.email or ''
        if hasattr(request.user, 'profile') and request.user.profile.phone:
            initial['phone'] = request.user.profile.phone

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            msg = form.save()
            site_settings = SiteSettings.objects.first()
            to_email = getattr(site_settings, 'email', None) if site_settings else None
            if to_email:
                subject_display = msg.get_subject_display() or 'Sans sujet'
                body = (
                    f"Nom : {msg.name}\n"
                    f"Email : {msg.email}\n"
                    f"Téléphone : {msg.phone or '—'}\n"
                    f"Sujet : {subject_display}\n\n"
                    f"Message :\n{msg.message}"
                )
                try:
                    send_mail(
                        subject=f"[Contact] {subject_display} – {msg.name}",
                        message=body,
                        from_email=django_settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[to_email],
                        fail_silently=True,
                    )
                except Exception:
                    pass
            messages.success(
                request,
                "Votre message a bien été envoyé. Nous vous répondrons dans les plus brefs délais."
            )
            return redirect('core:contact')
    else:
        form = ContactForm(initial=initial)

    return render(request, 'core/contact.html', {'form': form})
