from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('search/', views.product_search, name='product_search'),
    path('favorites/', views.favorites_list, name='favorites_list'),
    path('favorite/<int:product_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('category/<slug:category_slug>/', views.product_list, name='product_list_by_category'),
    path('<slug:slug>/', views.product_detail, name='product_detail'),
]
