from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from . import api

router = DefaultRouter()
router.register(r'products', api.ProductViewSet)
router.register(r'categories', api.CategoryViewSet)
router.register(r'brands', api.BrandViewSet)

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('products/<slug:slug>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('compare/', views.compare_products, name='compare_products'),
    path('compare/add/<int:product_id>/', views.add_to_compare, name='add_to_compare'),
    path('compare/remove/<int:product_id>/', views.remove_from_compare, name='remove_from_compare'),
    path('compare/clear/', views.clear_compare, name='clear_compare'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
    path('review/add/<int:product_id>/', views.add_review, name='add_review'),
    path('alert/add/<int:product_id>/', views.set_price_alert, name='set_price_alert'),
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    
    # API URLs
    path('api/', include(router.urls)),
]
