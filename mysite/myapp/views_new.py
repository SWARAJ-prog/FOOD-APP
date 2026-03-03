from django.db import models
from .models import Item, Cart, CartItem, SavedForLater, Coupon, Order, OrderItem
from django.shortcuts import render , redirect
from django.http import HttpResponse
from .forms import ItemForm
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView , DetailView , CreateView
from django.views.generic.edit import CreateView , UpdateView , DeleteView
from django.urls import reverse_lazy
from django.core.paginator import Paginator
from django.views.decorators.cache import cache_page 
from django.views.decorators.vary import vary_on_headers
import logging
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.http import JsonResponse
from .serializers import ItemSerializer, OrderSerializer, CartSerializer
from rest_framework.response import Response 
from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly , IsAuthenticated , IsAdminUser
from rest_framework.authentication import TokenAuthentication , SessionAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication
from .permissions import IsOwnerOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend 
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle


logger = logging.getLogger(__name__)


#most efficient way to create api using rest framework is "viewsets" and "routers" methods which automatically creates all the api endpoints for us with less code and less chances of error
class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    authentication_classes = [JWTAuthentication]  # Allow both token and session authentication
    permission_classes = [IsOwnerOrReadOnly]  # Allow anyone to access the API
    filter_backends = [DjangoFilterBackend , OrderingFilter , SearchFilter]
    # filterset_fields = ['item_name' , 'item_price' , 'id']  # Allow filtering by dietary type and username
    # ordering_fields = ['item_name', 'item_price']  # Allow ordering by name, price, and creation date
    search_fields = ['item_name', 'item_price', 'user_name__username']  # Allow searching by name, description, and username
    throttle_classes = [UserRateThrottle, AnonRateThrottle]  # Apply throttling to the API


# ===================== ORDER VIEW SET =====================

class OrderViewSet(viewsets.ModelViewSet):
    """ViewSet for Orders API"""
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    authentication_classes = [JWTAuthentication, TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticatedOrReadOnly]
    throttle_classes = [UserRateThrottle, AnonRateThrottle]
    
    def get_queryset(self):
        """Return orders for the current authenticated user"""
        user = self.request.user
        if user.is_authenticated:
            return Order.objects.filter(user=user).prefetch_related('order_items', 'order_items__item')
        return Order.objects.none()
    
    def perform_create(self, serializer):
        """Set the user to the current authenticated user"""
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def from_cart(self, request):
        """Create an order from the user's cart items"""
        user = request.user
        
        if not user.is_authenticated:
            return Response({'error': 'You must be logged in to create an order from cart'}, status=401)
        
        # Get the user's cart
        try:
            cart = Cart.objects.get(user=user)
        except Cart.DoesNotExist:
            return Response({'error': 'No cart found for this user'}, status=404)
        
        # Get cart items
        cart_items = cart.items.select_related('item').all()
        
        if not cart_items:
            return Response({'error': 'Your cart is empty'}, status=400)
        
        # Calculate total price and create order
        total_price = cart.total
        
        # Create the order
        order = Order.objects.create(
            user=user,
            total_price=total_price,
            status='pending'
        )
        
        # Create order items from cart items
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                item=cart_item.item,
                quantity=cart_item.quantity,
                price_at_order=cart_item.item.item_price
            )
        
        # If coupon was used, mark it as used
        if cart.coupon:
            cart.coupon.mark_as_used()
            cart.coupon = None
            cart.coupon_discount_percent = 0
            cart.save()
        
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=201)


# ===================== CART VIEW SET =====================

class CartViewSet(viewsets.ModelViewSet):
    """ViewSet for Cart API - shows cart items"""
    serializer_class = CartSerializer
    authentication_classes = [JWTAuthentication, TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticatedOrReadOnly]
    throttle_classes = [UserRateThrottle, AnonRateThrottle]
    
    def get_queryset(self):
        """Return cart for the current authenticated user"""
        user = self.request.user
        if user.is_authenticated:
            return Cart.objects.filter(user=user).prefetch_related('items', 'items__item')
        return Cart.objects.none()
