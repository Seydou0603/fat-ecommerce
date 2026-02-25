"""URLs de l'espace commercial dédié (comme /livraison/ pour les livreurs)."""
from django.urls import path
from . import views
from .decorators import commercial_space_required

app_name = 'commercial'

urlpatterns = [
    path('login/', views.commercial_login, name='login'),
    path('logout/', views.commercial_logout, name='logout'),
    path('', commercial_space_required(views.commercial_dashboard), name='dashboard'),
    path('commandes/', commercial_space_required(views.commercial_order_list), name='order_list'),
    path('commandes/<int:order_id>/', commercial_space_required(views.commercial_order_detail), name='order_detail'),
    path('commandes/<int:order_id>/annuler/', commercial_space_required(views.commercial_order_cancel), name='order_cancel'),
    path('commandes/<int:order_id>/envoyer-magasin/', commercial_space_required(views.commercial_order_send_magasinier), name='order_send_magasinier'),
    path('historique/', commercial_space_required(views.commercial_history), name='history'),
    path('notifications/', commercial_space_required(views.notification_list), name='notification_list'),
]
