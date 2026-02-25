from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=200, verbose_name='Nom')
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True, verbose_name='Description')
    image = models.ImageField(upload_to='categories/', blank=True, verbose_name='Image')
    icon_class = models.CharField(max_length=100, blank=True, default='fas fa-couch',
                                  verbose_name='Classe icone Font Awesome')
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Catégorie'
        verbose_name_plural = 'Catégories'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('products:product_list_by_category', args=[self.slug])

    def product_count(self):
        return self.products.filter(available=True).count()


class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products',
                                 on_delete=models.CASCADE, verbose_name='Catégorie')
    name = models.CharField(max_length=200, verbose_name='Nom')
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True, verbose_name='Description')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='Prix (FCFA)')
    old_price = models.DecimalField(max_digits=10, decimal_places=0, blank=True, null=True,
                                    verbose_name='Ancien prix (FCFA)')
    image = models.ImageField(upload_to='products/', blank=True, verbose_name='Image principale')
    image2 = models.ImageField(upload_to='products/', blank=True, verbose_name='Image 2')
    image3 = models.ImageField(upload_to='products/', blank=True, verbose_name='Image 3')
    stock = models.PositiveIntegerField(default=10, verbose_name='Stock')
    available = models.BooleanField(default=True, verbose_name='Disponible')
    featured = models.BooleanField(default=False, verbose_name='En vedette')
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created']
        verbose_name = 'Produit'
        verbose_name_plural = 'Produits'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        # Auto-disable if stock is 0
        if self.stock == 0:
            self.available = False
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('products:product_detail', args=[self.slug])

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int(((self.old_price - self.price) / self.old_price) * 100)
        return 0


class Favorite(models.Model):
    """Produits favoris pour les clients connectés."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='favorites')
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='favorited_by')
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')
        ordering = ['-created']
        verbose_name = 'Favori'
        verbose_name_plural = 'Favoris'

    def __str__(self):
        return f'{self.user.username} - {self.product.name}'
