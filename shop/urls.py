from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path("", views.index, name="ShopHome"),
    path("about/", views.about, name="AboutUs"),
    path("contact/", views.contact, name="ContactUs"),
    path("tracker/", views.tracker, name="TrackingStatus"),
    path("search/", views.search, name="Search"),
    path("products/<int:myid>/", views.productView, name="ProductView"),  # ✅ Added trailing slash
    path("checkout/", views.checkout, name="Checkout"),
    path("all-products/", views.all_products_api, name="Api"),
    path("all-categories/" , views.categories_api , name='All_categories'),
    path('create-category/', views.create_category),
    path('create-product/', views.create_product),
    path('edit-product/<int:product_id>/', views.edit_product),
    path('delete-product/', views.delete_product),
    path('website-settings/', views.website_settings_api, name='website-settings'),
    path('api/product/<int:product_id>/', views.product_detail_api, name='api_product_detail'),
    path('api/categories-list/', views.api_categories, name='api_categories_list'),
    path('contact-Api/', views.contact_api, name='contact-api'),
    path('contact-Api/<int:pk>/', views.contact_detail, name='contact-detail'),
    
    # Authentication APIs
    path('api/auth/signup/', views.signup_api, name='api_signup'),
    path('api/auth/login/', views.login_api, name='api_login'),
    path('api/auth/check/', views.check_auth_api, name='api_check_auth'),
    
    # Wishlist APIs
    path('api/wishlist/', views.wishlist_api, name='api_wishlist'),
    path('api/wishlist/<int:wishlist_id>/', views.wishlist_remove_api, name='api_wishlist_remove'),
    
    # Checkout & Orders APIs
    path('api/checkout/', views.checkout_create_api, name='api_checkout'),
    path('api/orders/', views.orders_history_api, name='api_orders_history'),
    path('api/order-history-all-user/', views.admin_orders_history_api,name='admin_orders_history_api'),
    path('api/order/<int:order_id>/update-status/', views.update_order_status_api, name='update_order_status_api'),
    path('api/wishlist/<int:wishlist_id>/update-quantity/', views.wishlist_update_quantity_api, name='wishlist_update_quantity_api'),
    
    # Template pages
    path('login/', views.login_page, name='login_page'),
    path('signup/', views.signup_page, name='signup_page'),
    path('checkout-page/', views.checkout_page, name='checkout_page'),
    path('orders/', views.orders_page, name='orders_page'),

]