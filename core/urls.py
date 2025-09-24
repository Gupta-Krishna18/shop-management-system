from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('products/', views.product_list, name='product_list'),
    # Cart routes
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),


    path('order/place/', views.place_order, name='place_order'),
    path('order/history/', views.order_history, name='order_history'),

       # Admin Panel URLs
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/products/', views.manage_products, name='manage_products'),
    path('admin/orders/', views.manage_orders, name='manage_orders'),
    path('admin/order/<int:order_id>/', views.order_detail, name='order_detail'),
]
