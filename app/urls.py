from django.conf import settings
from django.urls import path, include
from .views import *
from django.conf.urls.static import static

urlpatterns = [
    path('',home),
    path('register',register_view,name='register'),
    path('login/',login_view,name='login'),
    path('logout/',logout_view,name='logout'),
    path('manage/',manage,name='manage'),
    path('home/',home,name='home'),
    path('manage_category/',manage_category, name='manage_category'),
    path('add_category/',add_category, name='add_category'),
    path('manage_brand/',manage_brand, name='manage_brand'),
    path('add_brand/',add_brand,name='add_brand'),
    path('manage_product/',manage_product, name='manage_product'),
    path('add_product/',add_product, name='add_product'),
    path('manage_order/',manage_order, name='manage_order'),
    path('deleteCategory/<int:id>',delete_category,name='delete'),
    path('deleteBrand/<int:id>',delete_brand,name='deleteBrand'),
    path('deleteProduct/<int:id>',deleteProduct,name='deleteProduct'),
    path('add_to_cart/',add_to_cart,name='add_to_cart'),
    path('add_to_wishlist/',add_to_wishlist,name='add_to_wishlist'),
    path('view_cart/',view_cart,name='view_cart'),
    path('view_wishlist/',view_wishlist,name='view_wishlist'),
    path('checkout/',checkout,name='checkout'),
    path('order_success/',order_success,name='order_success'),
    path('update_order/<int:order_id>',update_order,name='update_order'),
    path('my_orders',my_orders,name='my_orders'),
    path('cart_delete/<int:item_id>/',cart_delete,name='cart_delete'),
    path('wishlist_add-to-cart/<int:product_id>/', add_wishlist_to_cart, name='wishlist_add_to_cart'),
    path('wishlist_remove/<int:item_id>/', remove_from_wishlist, name='wishlist_remove'),
    path('logout/', logout_view, name='logout'),


]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
