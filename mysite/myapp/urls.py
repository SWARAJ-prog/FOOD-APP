from django.contrib import admin
from django.urls import path , include
from .import views
from django.views.decorators.cache import cache_page
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


app_name = "myapp" #this is namespacing which removes conflicts when the name like index and detail given below should not be repeated as working on many projects
#that's why we use this namespace function which shows NoReverseMatch error page
router = DefaultRouter()
router.register(r"items", views.ItemViewSet, basename='item')
router.register(r"orders", views.OrderViewSet, basename='order')


urlpatterns = [
    path("api/token", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path('api/', include(router.urls)),
    #URL PATTERNS OF API
    # path('items-json/',views.item_list_json,name='item_list_json'),
    #URL PATTERNS OF API USING REST FRAMEWORK
    # path('api/items/',views.ItemListCreateAPI.as_view(),name='item_list_api'),
    # #URL PATTERNS USING REST FOR SINGLE ITEM
    # path('api/items/<int:pk>/',views.ItemRetrieveUpdateDestroyAPI.as_view(),name='item_detail_api'),
    # #URL PATTERNS OF DJANGO APP
    path('',views.index,name='index'),
    path('cart/',views.cart_view,name='cart'),
    path('cart/add/<int:item_id>/',views.add_to_cart,name='add_to_cart'),
    path('cart/remove/<int:item_id>/',views.remove_from_cart,name='remove_from_cart'),
    path('cart/update/<int:item_id>/',views.update_cart_item,name='update_cart_item'),
    path('cart/clear/',views.clear_cart,name='clear_cart'),
    path('cart/save-for-later/<int:item_id>/',views.save_for_later,name='save_for_later'),
    path('cart/move-to-cart/<int:item_id>/',views.move_to_cart,name='move_to_cart'),
    path('cart/remove-saved/<int:item_id>/',views.remove_saved_item,name='remove_saved_item'),
    path('cart/count/',views.get_cart_count,name='get_cart_count'),
    path('cart/apply-coupon/',views.apply_coupon,name='apply_coupon'),
    path('cart/remove-coupon/',views.remove_coupon,name='remove_coupon'),
    path('api/cart-items/',views.get_cart_items_api,name='get_cart_items_api'),

    path('contact/',views.contact,name='contact'),
    path('about/',views.about,name='about'),
    path('<int:id>/',views.detail,name='detail'),
    path('add/',views.create_item,name='create_item'),

    path('update/<int:pk>/',views.ItemUpdateView.as_view(),name='update_item'),
    path('delete/<int:pk>/',views.ItemDeleteView.as_view(),name='delete_item'),
    
    # ===================== NEW FEATURES URLs =====================
    
    # Review URLs
    path('review/<int:item_id>/', views.add_review, name='add_review'),
    path('review/helpful/<int:review_id>/', views.mark_review_helpful, name='mark_review_helpful'),
    
    # Address URLs
    path('addresses/', views.addresses_view, name='addresses'),
    path('addresses/add/', views.add_address, name='add_address'),
    path('addresses/edit/<int:address_id>/', views.edit_address, name='edit_address'),
    path('addresses/delete/<int:address_id>/', views.delete_address, name='delete_address'),
    path('addresses/set-default/<int:address_id>/', views.set_default_address, name='set_default_address'),
    
    # Favorites URLs
    path('favorites/', views.favorites_view, name='favorites'),
    path('favorites/add/<int:item_id>/', views.add_to_favorites, name='add_to_favorites'),
    path('favorites/remove/<int:item_id>/', views.remove_from_favorites, name='remove_from_favorites'),
    path('favorites/check/<int:item_id>/', views.check_favorite, name='check_favorite'),
    
    # Order Tracking URLs
    path('orders/', views.my_orders_view, name='my_orders'),
    path('orders/track/<int:order_id>/', views.order_tracking_view, name='order_tracking'),
    path('orders/reorder/<int:order_id>/', views.reorder_items, name='reorder_items'),
    
    # Category URLs
    path('categories/', views.category_list, name='categories'),
    path('category/<slug:category_slug>/', views.category_detail, name='category_detail'),
    
    # Special Items URLs
    path('popular/', views.popular_items, name='popular_items'),
    path('specials/', views.special_items, name='special_items'),
    path('new-arrivals/', views.new_arrivals, name='new_arrivals'),
    
    # Restaurant URLs
    path('restaurants/', views.restaurant_list, name='restaurants'),
    path('restaurant/<slug:slug>/', views.restaurant_detail, name='restaurant_detail'),
    path('restaurant/<int:restaurant_id>/review/', views.add_restaurant_review, name='add_restaurant_review'),
    
    # Checkout URLs
    path('checkout/', views.checkout_view, name='checkout'),
    path('checkout/place-order/', views.place_order, name='place_order'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
]
# here pk is primary key which is by default used in class based views instead of id
