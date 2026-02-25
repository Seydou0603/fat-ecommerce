from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from cart.cart import Cart
from .models import Order, OrderItem
from .forms import OrderCreateForm


def checkout(request):
    """Checkout accessible with or without account (guest checkout)."""
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, 'Votre panier est vide.')
        return redirect('products:product_list')

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.total = cart.get_total_price()
            order.save()

            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['quantity'],
                )
                # Decrease stock
                product = item['product']
                product.stock = max(0, product.stock - item['quantity'])
                product.save()

            cart.clear()

            messages.success(request, 'Votre commande a été passée avec succès !')
            # Store order number in session for guest access
            request.session['last_order_number'] = order.order_number
            return redirect('orders:order_confirmation', order_number=order.order_number)
    else:
        initial = {}
        if request.user.is_authenticated:
            initial['full_name'] = f'{request.user.first_name} {request.user.last_name}'.strip()
            initial['email'] = request.user.email
            if hasattr(request.user, 'profile'):
                profile = request.user.profile
                initial['phone'] = profile.phone
                initial['address'] = profile.address
                initial['commune'] = profile.commune
                initial['quartier'] = profile.quartier
                initial['city'] = profile.city
        form = OrderCreateForm(initial=initial)

    context = {
        'form': form,
        'cart': cart,
    }
    return render(request, 'orders/checkout.html', context)


def order_confirmation(request, order_number):
    """Confirmation page - accessible by logged-in user or guest with session."""
    if request.user.is_authenticated:
        order = get_object_or_404(Order, order_number=order_number, user=request.user)
    else:
        # Guest: only allow access if it's the order they just placed
        session_order = request.session.get('last_order_number')
        if session_order != order_number:
            messages.error(request, 'Accès non autorisé.')
            return redirect('core:home')
        order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'orders/order_confirmation.html', {'order': order})


def _normalize_phone(raw):
    phone = (raw or '').strip().replace(' ', '')
    if phone and not phone.startswith('+'):
        phone = '+223' + phone
    return phone


def order_track(request):
    """Track an order by order number and phone (for guests)."""
    order = None
    if request.method == 'POST':
        order_number = request.POST.get('order_number', '').strip()
        phone = _normalize_phone(request.POST.get('phone', ''))
        try:
            order = Order.objects.get(order_number=order_number, phone=phone)
        except Order.DoesNotExist:
            orders = Order.objects.filter(order_number=order_number)
            for o in orders:
                if _normalize_phone(o.phone) == phone:
                    order = o
                    break
            if order is None:
                messages.error(request, 'Commande introuvable. Vérifiez le numéro de commande et le téléphone.')
    return render(request, 'orders/order_track.html', {'order': order})
