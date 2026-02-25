from .models import Category


def categories_with_products():
    """Catégories ayant au moins un produit disponible (pour nav et listes)."""
    return Category.objects.filter(products__available=True).distinct().order_by('name')


def categories_context(request):
    """Rend les catégories (avec produits uniquement) pour la barre de navigation."""
    return {
        'categories_nav': categories_with_products()[:10]
    }
