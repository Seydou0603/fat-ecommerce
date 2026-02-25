from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count, Q, Sum
from accounts.models import Profile
from orders.models import Order
from .models import Livreur
from .forms import LivreurCreationForm


class LivreurProfileInline(admin.StackedInline):
    """Inline pour modifier le profil du livreur."""
    model = Profile
    can_delete = False
    verbose_name = 'Informations livreur'
    verbose_name_plural = 'Informations livreur'
    fields = ['phone', 'address', 'quartier', 'commune', 'city']


class LivreurDeliveriesInline(admin.TabularInline):
    """Inline en lecture seule pour voir les livraisons assignées."""
    model = Order
    fk_name = 'delivery_person'
    verbose_name = 'Livraison'
    verbose_name_plural = 'Livraisons assignées'
    fields = ['order_number', 'full_name', 'commune', 'quartier',
              'total', 'status', 'delivery_accepted', 'created']
    readonly_fields = ['order_number', 'full_name', 'commune', 'quartier',
                       'total', 'status', 'delivery_accepted', 'created']
    extra = 0
    max_num = 0  # Pas d'ajout depuis ici
    can_delete = False
    ordering = ['-created']

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Livreur)
class LivreurAdmin(admin.ModelAdmin):
    # --- Liste ---
    list_display = [
        'get_full_name', 'username', 'get_phone', 'get_city',
        'get_deliveries_count', 'get_in_progress', 'get_delivered',
        'get_status_badge', 'date_joined'
    ]
    list_filter = ['is_active', 'date_joined']
    search_fields = ['username', 'first_name', 'last_name', 'email', 'profile__phone']
    list_per_page = 25
    ordering = ['-date_joined']

    # --- Actions en masse ---
    actions = ['bloquer_livreurs', 'debloquer_livreurs']

    # --- Formulaire de création ---
    add_form = LivreurCreationForm

    # --- Formulaire de modification ---
    def get_fieldsets(self, request, obj=None):
        if obj is None:
            # Création
            return (
                ('Identifiants', {
                    'fields': ('username', 'password1', 'password2'),
                }),
                ('Informations personnelles', {
                    'fields': ('first_name', 'last_name', 'email'),
                }),
                ('Contact & Adresse', {
                    'fields': ('phone', 'city', 'commune', 'quartier', 'address'),
                }),
            )
        # Modification
        return (
            ('Identifiants', {
                'fields': ('username', 'email'),
            }),
            ('Informations personnelles', {
                'fields': ('first_name', 'last_name'),
            }),
            ('Statut', {
                'fields': ('is_active',),
                'description': 'Décochez "Actif" pour bloquer ce livreur.',
            }),
        )

    def get_inlines(self, request, obj=None):
        if obj is not None:
            return [LivreurProfileInline, LivreurDeliveriesInline]
        return []

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            kwargs['form'] = self.add_form
        return super().get_form(request, obj, **kwargs)

    def get_readonly_fields(self, request, obj=None):
        if obj is not None:
            return ['username', 'date_joined']
        return []

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # Récupérer le profil directement depuis la DB (évite le cache Django)
        from accounts.models import Profile
        profile, created = Profile.objects.get_or_create(user=obj)
        # Toujours forcer le rôle livreur
        profile.role = 'livreur'
        # Si c'est une création, récupérer les infos du formulaire
        if not change:
            profile.phone = form.cleaned_data.get('phone', '')
            profile.city = form.cleaned_data.get('city', '')
            profile.commune = form.cleaned_data.get('commune', '')
            profile.quartier = form.cleaned_data.get('quartier', '')
            profile.address = form.cleaned_data.get('address', '')
        profile.save()

    # --- Colonnes personnalisées ---
    def get_full_name(self, obj):
        name = f'{obj.first_name} {obj.last_name}'.strip()
        return name or obj.username
    get_full_name.short_description = 'Nom complet'
    get_full_name.admin_order_field = 'first_name'

    def get_phone(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.phone or '-'
        return '-'
    get_phone.short_description = 'Téléphone'

    def get_city(self, obj):
        if hasattr(obj, 'profile'):
            parts = [obj.profile.commune, obj.profile.city]
            return ', '.join(p for p in parts if p) or '-'
        return '-'
    get_city.short_description = 'Localisation'

    def get_deliveries_count(self, obj):
        return Order.objects.filter(delivery_person=obj).count()
    get_deliveries_count.short_description = 'Total assignées'

    def get_in_progress(self, obj):
        count = Order.objects.filter(
            delivery_person=obj, status='shipping'
        ).count()
        if count > 0:
            return format_html('<span style="color:#E8771A;font-weight:700;">{}</span>', count)
        return format_html('<span>{}</span>', 0)
    get_in_progress.short_description = 'En cours'

    def get_delivered(self, obj):
        count = Order.objects.filter(
            delivery_person=obj, status='delivered'
        ).count()
        if count > 0:
            return format_html('<span style="color:#2ECC71;font-weight:700;">{}</span>', count)
        return format_html('<span>{}</span>', 0)
    get_delivered.short_description = 'Livrées'

    def get_status_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="background:#D4EDDA;color:#155724;padding:4px 12px;'
                'border-radius:50px;font-size:0.8em;font-weight:600;">{}</span>',
                'Actif'
            )
        return format_html(
            '<span style="background:#F8D7DA;color:#721C24;padding:4px 12px;'
            'border-radius:50px;font-size:0.8em;font-weight:600;">{}</span>',
            'Bloqué'
        )
    get_status_badge.short_description = 'Statut'

    # --- Actions ---
    @admin.action(description='Bloquer les livreurs sélectionnés')
    def bloquer_livreurs(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} livreur(s) bloqué(s).')

    @admin.action(description='Débloquer les livreurs sélectionnés')
    def debloquer_livreurs(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} livreur(s) débloqué(s).')

    # --- Permissions ---
    def has_module_permission(self, request):
        return request.user.is_superuser or request.user.is_staff

    def get_queryset(self, request):
        return Livreur.objects.all()
