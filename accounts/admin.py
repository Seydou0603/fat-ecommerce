from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Profile
from products.models import Favorite


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profil'
    fields = ['role', 'phone', 'address', 'quartier', 'commune', 'city']


class FavoriteInline(admin.TabularInline):
    model = Favorite
    extra = 0
    autocomplete_fields = ['product']
    verbose_name = 'Favori'
    verbose_name_plural = 'Favoris'
    readonly_fields = ['created']


# Unregister the default User admin and register with Profile inline
admin.site.unregister(User)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'get_role', 'is_active']
    list_filter = ['is_active', 'is_staff', 'profile__role']

    def get_inlines(self, request, obj=None):
        """Profile et Favoris uniquement en modification (pas à la création)."""
        if obj is not None:
            return [ProfileInline, FavoriteInline]
        return []

    def get_role(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.get_role_display()
        return '-'
    get_role.short_description = 'Rôle'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone', 'commune', 'quartier', 'city']
    list_filter = ['role', 'city']
    search_fields = ['user__username', 'user__email', 'phone', 'city']
    list_editable = ['role']
