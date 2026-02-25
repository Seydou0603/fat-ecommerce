from django.contrib import admin
from django.contrib.auth.models import User
from .models import Order, OrderItem, DeliveryNotification


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'full_name', 'email', 'phone',
                    'city', 'commune', 'total', 'status', 'assigned_magasinier', 'delivery_person_name',
                    'is_guest_order', 'created']
    list_filter = ['status', 'created', 'city', 'delivery_person', 'assigned_magasinier']
    list_editable = ['status']
    search_fields = ['order_number', 'full_name', 'email', 'phone']
    inlines = [OrderItemInline]
    list_per_page = 25
    readonly_fields = ['order_number', 'total', 'created', 'updated']
    fieldsets = (
        ('Informations commande', {
            'fields': ('order_number', 'user', 'status', 'total', 'created', 'updated')
        }),
        ('Client', {
            'fields': ('full_name', 'email', 'phone')
        }),
        ('Adresse de livraison', {
            'fields': ('address', 'quartier', 'commune', 'city', 'additional_info')
        }),
        ('Workflow commercial (propre au commercial)', {
            'fields': ('assigned_magasinier', 'facture_ok', 'bon_ok', 'commercial_validated_at', 'cancel_reason'),
            'classes': ('collapse',),
        }),
        ('Workflow magasinier (propre au magasinier)', {
            'fields': ('facture_ok_magasinier', 'bon_ok_magasinier', 'fourni_ok', 'fourni_at'),
            'classes': ('collapse',),
        }),
        ('Refus / annulation (livreur)', {
            'fields': ('refusal_reason', 'refusal_note'),
            'classes': ('collapse',),
        }),
        ('Assignation livreur', {
            'fields': ('delivery_person', 'delivery_accepted', 'delivered_at'),
            'classes': ('wide',),
        }),
    )

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Filtrer delivery_person (livreurs) et assigned_magasinier (magasiniers)."""
        if db_field.name == 'delivery_person':
            kwargs['queryset'] = User.objects.filter(profile__role='livreur')
        elif db_field.name == 'assigned_magasinier':
            kwargs['queryset'] = User.objects.filter(profile__role='magasinier')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        """Créer une notification quand un livreur est assigné."""
        old_delivery_person = None
        if change and obj.pk:
            try:
                old_obj = Order.objects.get(pk=obj.pk)
                old_delivery_person = old_obj.delivery_person
            except Order.DoesNotExist:
                pass

        super().save_model(request, obj, form, change)

        # Si un livreur a été assigné (nouveau ou changé)
        if obj.delivery_person and obj.delivery_person != old_delivery_person:
            # Mettre le statut à "assignée" si pas déjà en livraison
            if obj.status in ('pending', 'accepted'):
                obj.status = 'assigned'
                obj.save()

            # Créer une notification
            DeliveryNotification.objects.create(
                recipient=obj.delivery_person,
                order=obj,
                notification_type='new_assignment',
                title='Nouvelle commande assignée',
                message=f'La commande {obj.order_number} de {obj.full_name} '
                        f'({obj.commune}, {obj.quartier}) vous a été assignée. '
                        f'Total: {obj.total} FCFA.'
            )

    def is_guest_order(self, obj):
        return obj.user is None
    is_guest_order.boolean = True
    is_guest_order.short_description = 'Invité'

    def delivery_person_name(self, obj):
        if obj.delivery_person:
            name = f'{obj.delivery_person.first_name} {obj.delivery_person.last_name}'.strip()
            return name or obj.delivery_person.username
        return '-'
    delivery_person_name.short_description = 'Livreur'


@admin.register(DeliveryNotification)
class DeliveryNotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'recipient', 'notification_type', 'is_read', 'created']
    list_filter = ['notification_type', 'is_read', 'created']
    search_fields = ['title', 'message', 'recipient__username']
    readonly_fields = ['created']
