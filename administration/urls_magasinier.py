"""URLs de l'espace magasinier dédié (comme /livraison/ pour les livreurs)."""
from django.urls import path
from . import views
from .decorators import magasinier_space_required

app_name = 'magasinier'

urlpatterns = [
    path('login/', views.magasinier_login, name='login'),
    path('logout/', views.magasinier_logout, name='logout'),
    path('', magasinier_space_required(views.magasinier_dashboard), name='dashboard'),
    path('commandes/', magasinier_space_required(views.magasinier_order_list), name='order_list'),
    path('commandes/<int:order_id>/', magasinier_space_required(views.magasinier_order_detail), name='order_detail'),
    path('commandes/<int:order_id>/traiter/', magasinier_space_required(views.magasinier_order_process), name='order_process'),
    path('historique/', magasinier_space_required(views.magasinier_history), name='history'),
    path('notifications/', magasinier_space_required(views.notification_list), name='notification_list'),
]
