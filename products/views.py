from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Category, Product, Favorite
from .context_processors import categories_with_products


def product_list(request, category_slug=None):
    categories = categories_with_products()
    products = Product.objects.filter(available=True)
    current_category = None

    if category_slug:
        current_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=current_category)

    # Price filter
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # Sorting
    sort = request.GET.get('sort', 'newest')
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'name':
        products = products.order_by('name')
    else:
        products = products.order_by('-created')

    # Get user favorites for highlighting
    user_favorites = []
    if request.user.is_authenticated:
        user_favorites = list(
            Favorite.objects.filter(user=request.user).values_list('product_id', flat=True)
        )

    # Pagination
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    products = paginator.get_page(page)

    context = {
        'categories': categories,
        'products': products,
        'current_category': current_category,
        'current_sort': sort,
        'user_favorites': user_favorites,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)
    related_products = Product.objects.filter(
        category=product.category, available=True
    ).exclude(id=product.id)[:4]

    is_favorite = False
    user_favorites = []
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, product=product).exists()
        user_favorites = list(
            Favorite.objects.filter(user=request.user).values_list('product_id', flat=True)
        )

    context = {
        'product': product,
        'related_products': related_products,
        'is_favorite': is_favorite,
        'user_favorites': user_favorites,
    }
    return render(request, 'products/product_detail.html', context)


def product_search(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(available=True)

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )

    user_favorites = []
    if request.user.is_authenticated:
        user_favorites = list(
            Favorite.objects.filter(user=request.user).values_list('product_id', flat=True)
        )

    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    products = paginator.get_page(page)

    context = {
        'products': products,
        'query': query,
        'user_favorites': user_favorites,
    }
    return render(request, 'products/product_search.html', context)


@login_required
@require_POST
def toggle_favorite(request, product_id):
    """Add or remove a product from favorites via AJAX."""
    product = get_object_or_404(Product, id=product_id)
    favorite, created = Favorite.objects.get_or_create(
        user=request.user, product=product
    )

    if not created:
        favorite.delete()
        is_favorite = False
        message = f'{product.name} retiré des favoris.'
    else:
        is_favorite = True
        message = f'{product.name} ajouté aux favoris !'

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'is_favorite': is_favorite,
            'message': message,
            'favorites_count': Favorite.objects.filter(user=request.user).count(),
        })
    return redirect(product.get_absolute_url())


@login_required
def favorites_list(request):
    """Display list of user's favorite products."""
    favorites = Favorite.objects.filter(user=request.user).select_related('product', 'product__category')
    context = {
        'favorites': favorites,
    }
    return render(request, 'products/favorites.html', context)
