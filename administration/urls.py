from django.urls import path
from . import views

app_name = 'administration'

urlpatterns = [
    # Auth
    path('login/', views.admin_login, name='login'),
    path('logout/', views.admin_logout, name='logout'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Espace Commercial (pages dédiées)
    path('commercial/', views.commercial_dashboard, name='commercial_dashboard'),
    path('commercial/commandes/', views.commercial_order_list, name='commercial_order_list'),
    path('commercial/commandes/<int:order_id>/', views.commercial_order_detail, name='commercial_order_detail'),
    path('commercial/commandes/<int:order_id>/annuler/', views.commercial_order_cancel, name='commercial_order_cancel'),
    path('commercial/commandes/<int:order_id>/envoyer-magasin/', views.commercial_order_send_magasinier, name='commercial_order_send_magasinier'),
    path('commercial/historique/', views.commercial_history, name='commercial_history'),

    # Espace Magasinier (pages dédiées)
    path('magasinier/', views.magasinier_dashboard, name='magasinier_dashboard'),
    path('magasinier/commandes/', views.magasinier_order_list, name='magasinier_order_list'),
    path('magasinier/commandes/<int:order_id>/', views.magasinier_order_detail, name='magasinier_order_detail'),
    path('magasinier/commandes/<int:order_id>/traiter/', views.magasinier_order_process, name='magasinier_order_process'),
    path('magasinier/historique/', views.magasinier_history, name='magasinier_history'),

    # Utilisateurs
    path('utilisateurs/', views.user_list, name='user_list'),
    path('utilisateurs/creer/', views.user_create, name='user_create'),
    path('utilisateurs/<int:user_id>/', views.user_detail, name='user_detail'),
    path('utilisateurs/<int:user_id>/modifier/', views.user_edit, name='user_edit'),
    path('utilisateurs/<int:user_id>/toggle/', views.user_toggle_active, name='user_toggle'),

    # Produits
    path('produits/', views.product_list, name='product_list'),
    path('produits/ajouter/', views.product_create, name='product_create'),
    path('produits/<int:product_id>/modifier/', views.product_edit, name='product_edit'),
    path('produits/<int:product_id>/supprimer/', views.product_delete, name='product_delete'),
    path('produits/<int:product_id>/toggle/', views.product_toggle, name='product_toggle'),

    # Catégories
    path('categories/', views.category_list, name='category_list'),
    path('categories/ajouter/', views.category_create, name='category_create'),
    path('categories/<int:category_id>/modifier/', views.category_edit, name='category_edit'),
    path('categories/<int:category_id>/supprimer/', views.category_delete, name='category_delete'),

    # Commandes
    path('commandes/', views.order_list, name='order_list'),
    path('commandes/<int:order_id>/', views.order_detail, name='order_detail'),
    path('commandes/<int:order_id>/assigner/', views.order_assign, name='order_assign'),
    path('commandes/<int:order_id>/statut/', views.order_status, name='order_status'),
    path('commandes/<int:order_id>/commercial/annuler/', views.order_cancel_commercial, name='order_cancel_commercial'),
    path('commandes/<int:order_id>/commercial/envoyer-magasin/', views.order_validate_send_magasinier, name='order_validate_send_magasinier'),
    path('commandes/<int:order_id>/magasinier/traiter/', views.order_magasinier_assign_or_ready, name='order_magasinier_assign_or_ready'),

    # Ventes
    path('ventes/', views.sales_dashboard, name='sales_dashboard'),

    # Personnel
    path('personnel/', views.personnel_list, name='personnel_list'),
    path('personnel/creer/', views.personnel_create, name='personnel_create'),
    path('personnel/<int:user_id>/modifier/', views.personnel_edit, name='personnel_edit'),
    path('personnel/<int:user_id>/toggle/', views.personnel_toggle, name='personnel_toggle'),

    # Notifications
    path('notifications/', views.notification_list, name='notification_list'),

    # Exports
    path('export/commandes/csv/', views.export_orders_csv, name='export_orders_csv'),
    path('export/ventes/csv/', views.export_sales_csv, name='export_sales_csv'),
]
