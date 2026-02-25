from django.urls import path
from . import views

app_name = 'delivery'

urlpatterns = [
    path('login/', views.delivery_login, name='login'),
    path('logout/', views.delivery_logout, name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('toutes-commandes/', views.all_orders, name='all_orders'),
    path('commandes/', views.assigned_orders, name='assigned_orders'),
    path('commande/<str:order_number>/', views.order_detail, name='order_detail'),
    path('commande/<str:order_number>/prendre/', views.take_order, name='take_order'),
    path('commande/<str:order_number>/accepter/', views.accept_delivery, name='accept_delivery'),
    path('commande/<str:order_number>/confirmer/', views.confirm_delivery, name='confirm_delivery'),
    path('commande/<str:order_number>/annuler/', views.cancel_order, name='cancel_order'),
    path('historique/', views.delivery_history, name='delivery_history'),
    path('notifications/', views.notifications, name='notifications'),
    path('statistiques/', views.statistics, name='statistics'),
    path('api/check-new-orders/', views.check_new_orders, name='check_new_orders'),
]
