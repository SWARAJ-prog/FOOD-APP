from django.db import models
from .models import Item, Cart, CartItem, SavedForLater, Coupon, Order, OrderItem
from .models import Review, ReviewHelpful, DeliveryAddress, FoodCategory, ItemTag
from .models import ItemCategory, ItemTagAssociation, OrderDeliveryAddress, OrderStatusHistory
from .models import FavoriteItem, RecentlyViewed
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
from django.contrib import messages
from .serializers import ItemSerializer, OrderSerializer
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
    
    @action(detail=False, methods=['get'], url_path='cart-items')
    def cart_items(self, request):
        """View cart items through orders API endpoint"""
        user = request.user
        
        if not user.is_authenticated:
            return Response({'error': 'You must be logged in to view cart items'}, status=401)
        
        # Get the user's cart
        try:
            cart = Cart.objects.get(user=user)
        except Cart.DoesNotExist:
            return Response({
                'error': 'No cart found for this user', 
                'cart_items': [],
                'status': 'empty',
                'cart_total_items': 0,
                'cart_subtotal': 0,
                'cart_total': 0,
            }, status=200)
        
        # Get cart items
        cart_items = cart.items.select_related('item').all()
        
        # Use CartItemSerializer for consistent response
        from .serializers import CartItemSerializer
        serializer = CartItemSerializer(cart_items, many=True)
        
        # Determine cart status
        if not cart_items:
            cart_status = 'empty'
        elif cart.coupon:
            cart_status = 'coupon_applied'
        else:
            cart_status = 'active'
        
        response_data = {
            'cart_items': serializer.data,
            'status': cart_status,
            'cart_total_items': cart.total_items,
            'cart_subtotal': float(cart.subtotal),
            'cart_total': float(cart.total),
            'coupon_applied': cart.coupon is not None,
        }
        
        if cart.coupon:
            response_data['coupon_code'] = cart.coupon.code
            response_data['coupon_discount_percent'] = float(cart.coupon_discount_percent)
            response_data['discount_amount'] = float(cart.discount_amount)
        
        return Response(response_data, status=200)
    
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


    # def perform_create(self, serializer):
    #     serializer.save(user_name=self.request.user)  # Set the user_name to the logged-in user when creating an item


#rest framework
# @api_view(['GET', 'POST'])
# def item_list_api(request):
#     if request.method == 'GET':
#         items = Item.objects.all()
#         serializer = ItemSerializer(items, many=True)
#         return Response(serializer.data)
#     elif request.method == 'POST':
#         serializer = ItemSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors)

#class based view for rest framework
# class ItemListAPIView(APIView):
#     def get(self,request):
#         items = Item.objects.all()
#         serializer = ItemSerializer(items, many=True)
#         return Response(serializer.data)
    
#     def post(self,request):
#         serializer = ItemSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors)

#generic class based view for rest framework(more easier and less code)
# class ItemListCreateAPI(generics.ListCreateAPIView):
#     queryset = Item.objects.all()
#     serializer_class = ItemSerializer


#class based view for rest framework for single item
# class ItemDetailAPIView(APIView):
#     def get_object(self, id):
#         try:
#             return Item.objects.get(id=id)
#         except Item.DoesNotExist:
#             return None
        
#     def get(self,request,id):
#         item = self.get_object(id)
#         if not item:
#             return Response(status=404)
#         serializer = ItemSerializer(item)
#         return Response(serializer.data)
    
#     def put(self,request,id):
#         item = self.get_object(id)
#         if not item:
#             return Response(status=404)
#         serializer = ItemSerializer(item, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors)

#     def delete(self,request,id):
#         item = self.get_object(id)
#         if not item:
#             return Response(status=404)
#         item.delete()
#         return Response(status=204)        


# @api_view(['GET', 'PUT' , 'DELETE'])
# def item_detail_api(request, id):
#     items = Item.objects.get(id=id)
#     if request.method == 'GET':
#         serializer = ItemSerializer(items)
#         return Response(serializer.data)
#     elif request.method == 'PUT':
#         serializer = ItemSerializer(items, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors)
#     elif request.method == 'DELETE':
#         items.delete()
#         return Response(status=204)

#generic class based view for rest framework for single item(more easier and less code)
# class ItemRetrieveUpdateDestroyAPI(generics.RetrieveUpdateDestroyAPIView):
#     queryset = Item.objects.all()
#     serializer_class = ItemSerializer

# json response i.e. without framework
# def item_list_json(request):
#     items = Item.objects.all().values("id","item_name")
#     print(items)
#     return JsonResponse(list(items), safe=False)

# @login_required
# @cache_page(60 * 15)  # Cache the view for 15 minutes
# # above 60*15 means 15 minutes i.e. 50 * 15 seconds means the user will get the same page for 15 minutes and after that it will update the page with new data if there is any change in database
# @vary_on_headers("User-Agent")
# Vary the cache based on the presence of cookies (for logged-in users)[devices - mobile , desktop , laptop]

def index(request):
    logger.info("fetching items for index page from database")
    logger.info(f" At [{timezone.now().isoformat()}] User : {request.user} - Fetching items from {request.META.get('REMOTE_ADDR')}")
    
    # Get search query and dietary filter from request
    search_query = request.GET.get('q', '')
    dietary_filter = request.GET.get('diet', '')
    sort_by = request.GET.get('sort', 'name')
    
    # Start with all available items only
    item_list = Item.objects.filter(is_available=True)
    
    # Apply search filter if search query exists
    if search_query:
        item_list = item_list.filter(
            models.Q(item_name__icontains=search_query) | 
            models.Q(item_desc__icontains=search_query) |
            models.Q(user_name__username__icontains=search_query)
        )
    
    # Apply dietary filter if selected
    if dietary_filter:
        item_list = item_list.filter(dietary_type=dietary_filter)
    
    # Apply sorting
    if sort_by == 'name':
        item_list = item_list.order_by('item_name')
    elif sort_by == 'name_desc':
        item_list = item_list.order_by('-item_name')
    elif sort_by == 'price_low':
        item_list = item_list.order_by('item_price')
    elif sort_by == 'price_high':
        item_list = item_list.order_by('-item_price')
    elif sort_by == 'newest':
        item_list = item_list.order_by('-created_at')
    elif sort_by == 'oldest':
        item_list = item_list.order_by('created_at')
    
    logger.debug(f"Total items fetched: {item_list.count()}")
    paginator = Paginator(item_list, 6)  # Show 6 items per page.
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'page_obj': page_obj,
    }
    return render(request, "myapp/index.html", context)


# this is generic view or list view provided by django itself , more easier
# class IndexClassView(ListView):
#     model = Item
#     template_name = 'myapp/index.html'
#     context_object_name = 'item_list'
    

def detail(request,id):
    logger.info(f"Fetching details for item with id: {id}")
    try:
        item = get_object_or_404(Item, pk=id)
        item = Item.objects.get(id=id)
        logger.debug(f"Item fetched: {item.item_name}")
    except Exception as e:
        logger.error(f"Error fetching item with id {id} : {e}")
        raise

    context = {
        'item' : item
    }
    return render(request,"myapp/detail.html" , context)


# @cache_page(60 * 15)
# class DetailClassView(DetailView):
#     model = Item
#     template_name = 'myapp/detail.html'
#     context_object_name = 'item'


# @login_required
def create_item(request):
    form = ItemForm(request.POST or None)
    if request.method=="POST":
        form = ItemForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('myapp:index')
        # print("POST method is triggered")
        # print(request.POST)

    context = {
        'form':form
    }
    return render(request,'myapp/item-form.html',context)

# @cache_page(60 * 15)
# class ItemCreateView(CreateView):
#     model = Item
#     fields = ['item_name','item_desc','item_price','item_image']
#     # success_url = '/myapp/'
#     def form_valid(self, form):
#         form.instance.user_name = self.request.user
#         return super().form_valid(form)

# def update_item(request,id):
#     item = Item.objects.get(id=id)
#     form = ItemForm(request.POST or None , instance=item)
#     if request.method=="POST":
#         form = ItemForm(request.POST , instance=item)
#         if form.is_valid():
#             form.save()
#             return redirect('myapp:index')
#     context = {
#         'form':form
#     }
#     return render(request,'myapp/item-form.html',context)


# @cache_page(60 * 15)
class ItemUpdateView(UpdateView):
    model = Item
    fields = ['item_name','item_desc','item_price','item_image','dietary_type']
    template_name_suffix = "_update_form"
    
    def get_queryset(self):
        return Item.objects.filter(user_name=self.request.user)

# def delete_item(request,id):
#     item = Item.objects.get(id=id)
#     if request.method=="POST":
#         item.delete()
#         return redirect('myapp:index')
#     context = {
#         'item':item
#     }
#     return render(request,'myapp/item-form.html',context)

# @cache_page(60 * 15)
class ItemDeleteView(DeleteView):
    model = Item
    success_url = reverse_lazy('myapp:index')


def get_objects(request):
    for item in Item.objects.all():
        print(item.item_name)

def get_objects_optimized(request):
    items = Item.objects.only('item_name')
    for item in items:
        print(item.item_name)


# ===================== CART VIEWS =====================

def get_or_create_cart(request):
    """Get existing cart or create new one for user/guest"""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if session_key:
            cart = Cart.objects.filter(session_key=session_key).first()
            if not cart:
                cart = Cart.objects.create(session_key=session_key)
        else:
            request.session.create()
            session_key = request.session.session_key
            cart = Cart.objects.create(session_key=session_key)
    return cart


def cart_view(request):
    """Display the shopping cart"""
    from .models import CartItem, SavedForLater
    cart = get_or_create_cart(request)
    
    if request.user.is_authenticated:
        saved_items_list = SavedForLater.objects.filter(user=request.user).select_related('item')
    else:
        session_key = request.session.session_key
        saved_items_list = SavedForLater.objects.filter(session_key=session_key).select_related('item') if session_key else []
    
    context = {
        'cart': cart,
        'cart_items': cart.items.select_related('item'),
        'saved_items': saved_items_list,
    }
    return render(request, 'myapp/cart.html', context)


def add_to_cart(request, item_id):
    """Add item to cart"""
    from .models import CartItem, SavedForLater
    
    if request.method == 'POST' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        item = get_object_or_404(Item, id=item_id, is_available=True)
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity < 1:
            quantity = 1
        
        cart = get_or_create_cart(request)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            item=item,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        save_for_later = request.POST.get('save_for_later', 'false').lower() == 'true'
        if save_for_later:
            if cart_item:
                cart_item.delete()
            if request.user.is_authenticated:
                SavedForLater.objects.get_or_create(user=request.user, item=item)
            else:
                session_key = request.session.session_key
                SavedForLater.objects.get_or_create(session_key=session_key, item=item)
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'cart_total_items': cart.total_items,
                'cart_total': float(cart.subtotal),
                'message': f'{item.item_name} added to cart!'
            })
        
        return redirect('myapp:cart')
    
    return redirect('myapp:index')


def remove_from_cart(request, item_id):
    """Remove item from cart"""
    if request.method == 'POST' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart = get_or_create_cart(request)
        cart_item = CartItem.objects.filter(cart=cart, item_id=item_id).first()
        
        if cart_item:
            item_name = cart_item.item.item_name
            cart_item.delete()
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'cart_total_items': cart.total_items,
                    'cart_total': float(cart.subtotal),
                    'message': f'{item_name} removed from cart'
                })
        
        return redirect('myapp:cart')
    
    return redirect('myapp:cart')


def update_cart_item(request, item_id):
    """Update quantity of item in cart"""
    if request.method == 'POST':
        cart = get_or_create_cart(request)
        cart_item = CartItem.objects.filter(cart=cart, item_id=item_id).first()
        
        if cart_item:
            quantity = int(request.POST.get('quantity', 1))
            
            if quantity <= 0:
                cart_item.delete()
                message = f'{cart_item.item.item_name} removed from cart'
            else:
                cart_item.quantity = quantity
                cart_item.save()
                message = f'Quantity updated for {cart_item.item.item_name}'
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'cart_total_items': cart.total_items,
                    'cart_total': float(cart.subtotal),
                    'item_subtotal': float(cart_item.subtotal) if cart_item else 0,
                    'message': message
                })
        
        return redirect('myapp:cart')
    
    return redirect('myapp:cart')


def clear_cart(request):
    """Clear all items from cart"""
    if request.method == 'POST':
        cart = get_or_create_cart(request)
        cart.items.all().delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'cart_total_items': 0,
                'cart_total': 0,
                'message': 'Cart cleared'
            })
        
        return redirect('myapp:cart')
    
    return redirect('myapp:cart')


def save_for_later(request, item_id):
    """Save item for later (wishlist)"""
    from .models import CartItem, SavedForLater
    
    if request.method == 'POST':
        item = get_object_or_404(Item, id=item_id)
        
        cart = get_or_create_cart(request)
        CartItem.objects.filter(cart=cart, item=item).delete()
        
        if request.user.is_authenticated:
            SavedForLater.objects.get_or_create(user=request.user, item=item)
        else:
            session_key = request.session.session_key
            SavedForLater.objects.get_or_create(session_key=session_key, item=item)
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'{item.item_name} saved for later'
            })
        
        return redirect('myapp:cart')
    
    return redirect('myapp:cart')


def move_to_cart(request, item_id):
    """Move item from saved for later to cart"""
    from .models import CartItem, SavedForLater
    
    if request.method == 'POST':
        item = get_object_or_404(Item, id=item_id, is_available=True)
        
        if request.user.is_authenticated:
            SavedForLater.objects.filter(user=request.user, item=item).delete()
        else:
            session_key = request.session.session_key
            SavedForLater.objects.filter(session_key=session_key, item=item).delete()
        
        cart = get_or_create_cart(request)
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            item=item,
            defaults={'quantity': 1}
        )
        
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'cart_total_items': cart.total_items,
                'cart_total': float(cart.subtotal),
                'message': f'{item.item_name} moved to cart'
            })
        
        return redirect('myapp:cart')
    
    return redirect('myapp:cart')


def remove_saved_item(request, item_id):
    """Remove item from saved for later"""
    from .models import SavedForLater
    
    if request.method == 'POST':
        item = get_object_or_404(Item, id=item_id)
        
        if request.user.is_authenticated:
            SavedForLater.objects.filter(user=request.user, item=item).delete()
        else:
            session_key = request.session.session_key
            SavedForLater.objects.filter(session_key=session_key, item=item).delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'{item.item_name} removed from saved items'
            })
        
        return redirect('myapp:cart')
    
    return redirect('myapp:cart')


def get_cart_count(request):
    """AJAX endpoint to get cart count"""
    cart = get_or_create_cart(request)
    return JsonResponse({
        'cart_total_items': cart.total_items,
        'cart_total': float(cart.subtotal)
    })


def get_cart_items_api(request):
    """API endpoint to get cart items for floating cart"""
    cart = get_or_create_cart(request)
    cart_items = cart.items.select_related('item').all()
    
    # Use cart's coupon discount if applied, otherwise 0
    discount_percent = float(cart.coupon_discount_percent) if cart.coupon else 0
    
    items_data = []
    total_discounted = 0
    for cart_item in cart_items:
        discounted_subtotal = cart_item.get_discounted_subtotal(discount_percent)
        discounted_price = discounted_subtotal / cart_item.quantity if cart_item.quantity > 0 else 0
        total_discounted += discounted_subtotal
        items_data.append({
            'id': cart_item.id,
            'item': {
                'id': cart_item.item.id,
                'item_name': cart_item.item.item_name,
                'item_price': float(cart_item.item.item_price),
                'discounted_price': float(discounted_price),
                'item_image': cart_item.item.item_image,
            },
            'quantity': cart_item.quantity,
            'subtotal': float(cart_item.subtotal),
            'discounted_subtotal': float(discounted_subtotal),
        })
    
    response_data = {
        'items': items_data,
        'discounted_total': float(cart.total),
        'original_total': float(cart.subtotal),
        'discount_amount': float(cart.discount_amount),
        'coupon_applied': cart.coupon is not None,
    }
    
    if cart.coupon:
        response_data['coupon_code'] = cart.coupon.code
        response_data['coupon_discount_percent'] = float(cart.coupon.discount_percent)
    
    return JsonResponse(response_data)


# ===================== COUPON VIEWS =====================

def apply_coupon(request):
    """Apply coupon code to cart via AJAX"""
    if request.method == 'POST':
        coupon_code = request.POST.get('coupon_code', '').strip().upper()
        
        if not coupon_code:
            return JsonResponse({
                'success': False,
                'message': 'Please enter a coupon code'
            })
        
        try:
            coupon = Coupon.objects.get(code=coupon_code)
            cart = get_or_create_cart(request)
            
            # Check if coupon can be used
            if not coupon.can_use():
                if coupon.is_used:
                    return JsonResponse({
                        'success': False,
                        'message': 'This coupon has already been used'
                    })
                else:
                    return JsonResponse({
                        'success': False,
                        'message': 'This coupon is not active'
                    })
            
            # Apply coupon to cart
            if cart.apply_coupon(coupon):
                return JsonResponse({
                    'success': True,
                    'message': f'Coupon "{coupon_code}" applied successfully! {coupon.discount_percent}% off',
                    'coupon_code': coupon.code,
                    'discount_percent': float(coupon.discount_percent),
                    'discount_amount': float(cart.discount_amount),
                    'new_total': float(cart.total),
                    'original_total': float(cart.subtotal)
                })
            else:
                return JsonResponse({
                    'success': False,
                    'message': 'Failed to apply coupon'
                })
                
        except Coupon.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Invalid coupon code'
            })
    
    return JsonResponse({
        'success': False,
        'message': 'Invalid request method'
    })


def remove_coupon(request):
    """Remove applied coupon from cart via AJAX"""
    if request.method == 'POST':
        cart = get_or_create_cart(request)
        
        if cart.coupon:
            coupon_code = cart.coupon.code
            cart.remove_coupon()
            return JsonResponse({
                'success': True,
                'message': f'Coupon "{coupon_code}" removed successfully',
                'new_total': float(cart.total),
                'original_total': float(cart.subtotal)
            })
        else:
            return JsonResponse({
                'success': False,
                'message': 'No coupon applied'
            })
    
    return JsonResponse({
        'success': False,
        'message': 'Invalid request method'
    })


# ===================== CONTACT & ABOUT VIEWS =====================

def contact(request):
    """Contact page with form handling"""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        
        # Basic validation
        if not name or not email or not message:
            messages.error(request, 'Please fill in all required fields.')
            return render(request, 'myapp/contact.html')
        
        # Here you would typically send an email or save to database
        # For now, we'll just show a success message
        logger.info(f"Contact form submitted by {name} ({email}) - Subject: {subject}")
        messages.success(request, f'Thank you {name}! Your message has been received. We will get back to you within 24 hours.')
        return redirect('myapp:contact')
    
    return render(request, 'myapp/contact.html')


def about(request):
    """About Us page"""
    return render(request, 'myapp/about.html')


# ===================== NEW FEATURES VIEWS =====================

# ===================== REVIEW VIEWS =====================

@login_required
def add_review(request, item_id):
    """Add a review for an item"""
    if request.method == 'POST':
        item = get_object_or_404(Item, id=item_id)
        rating = int(request.POST.get('rating', 5))
        title = request.POST.get('title', '').strip()
        comment = request.POST.get('comment', '').strip()
        
        # Check if user already reviewed this item
        existing_review = Review.objects.filter(item=item, user=request.user).first()
        
        if existing_review:
            # Update existing review
            existing_review.rating = rating
            existing_review.title = title
            existing_review.comment = comment
            existing_review.save()
            messages.success(request, 'Your review has been updated!')
        else:
            # Create new review
            Review.objects.create(
                item=item,
                user=request.user,
                rating=rating,
                title=title,
                comment=comment
            )
            messages.success(request, 'Thank you for your review!')
        
        # Update item's average rating
        reviews = item.reviews.all()
        if reviews:
            avg_rating = sum(r.rating for r in reviews) / len(reviews)
            item.rating = round(avg_rating, 1)
            item.save()
        
        return redirect('myapp:detail', id=item_id)
    
    return redirect('myapp:detail', id=item_id)


@login_required
def mark_review_helpful(request, review_id):
    """Mark a review as helpful"""
    if request.method == 'POST':
        review = get_object_or_404(Review, id=review_id)
        
        # Check if user already marked as helpful
        existing = ReviewHelpful.objects.filter(review=review, user=request.user).first()
        
        if existing:
            # Remove the helpful mark
            existing.delete()
            review.helpful_count = max(0, review.helpful_count - 1)
            review.save()
            return JsonResponse({'success': True, 'helpful_count': review.helpful_count, 'marked': False})
        else:
            # Add helpful mark
            ReviewHelpful.objects.create(review=review, user=request.user)
            review.helpful_count += 1
            review.save()
            return JsonResponse({'success': True, 'helpful_count': review.helpful_count, 'marked': True})
    
    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)


# ===================== DELIVERY ADDRESS VIEWS =====================

@login_required
def addresses_view(request):
    """Manage delivery addresses"""
    addresses = DeliveryAddress.objects.filter(user=request.user, is_active=True)
    context = {
        'addresses': addresses,
    }
    return render(request, 'myapp/addresses.html', context)


@login_required
def add_address(request):
    """Add a new delivery address"""
    if request.method == 'POST':
        address_type = request.POST.get('address_type', 'home')
        full_name = request.POST.get('full_name', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()
        alternate_phone = request.POST.get('alternate_phone', '').strip()
        address_line1 = request.POST.get('address_line1', '').strip()
        address_line2 = request.POST.get('address_line2', '').strip()
        city = request.POST.get('city', '').strip()
        state = request.POST.get('state', '').strip()
        postal_code = request.POST.get('postal_code', '').strip()
        landmark = request.POST.get('landmark', '').strip()
        delivery_instructions = request.POST.get('delivery_instructions', '').strip()
        is_default = request.POST.get('is_default') == 'on'
        
        # Get latitude and longitude from form
        latitude = request.POST.get('latitude', '').strip()
        longitude = request.POST.get('longitude', '').strip()
        
        # Convert to decimal if provided
        try:
            latitude = float(latitude) if latitude else None
        except ValueError:
            latitude = None
        try:
            longitude = float(longitude) if longitude else None
        except ValueError:
            longitude = None
        
        if not all([full_name, phone_number, address_line1, city, state, postal_code]):
            messages.error(request, 'Please fill in all required fields.')
            return redirect('myapp:addresses')
        
        DeliveryAddress.objects.create(
            user=request.user,
            address_type=address_type,
            full_name=full_name,
            phone_number=phone_number,
            alternate_phone=alternate_phone,
            address_line1=address_line1,
            address_line2=address_line2,
            city=city,
            state=state,
            postal_code=postal_code,
            landmark=landmark,
            delivery_instructions=delivery_instructions,
            is_default=is_default,
            latitude=latitude,
            longitude=longitude,
            location_set=True if latitude and longitude else False
        )
        
        messages.success(request, 'Address added successfully!')
        return redirect('myapp:addresses')
    
    return redirect('myapp:addresses')


@login_required
def edit_address(request, address_id):
    """Edit an existing delivery address"""
    address = get_object_or_404(DeliveryAddress, id=address_id, user=request.user)
    
    if request.method == 'POST':
        address.address_type = request.POST.get('address_type', 'home')
        address.full_name = request.POST.get('full_name', '').strip()
        address.phone_number = request.POST.get('phone_number', '').strip()
        address.alternate_phone = request.POST.get('alternate_phone', '').strip()
        address.address_line1 = request.POST.get('address_line1', '').strip()
        address.address_line2 = request.POST.get('address_line2', '').strip()
        address.city = request.POST.get('city', '').strip()
        address.state = request.POST.get('state', '').strip()
        address.postal_code = request.POST.get('postal_code', '').strip()
        address.landmark = request.POST.get('landmark', '').strip()
        address.delivery_instructions = request.POST.get('delivery_instructions', '').strip()
        address.is_default = request.POST.get('is_default') == 'on'
        address.save()
        
        messages.success(request, 'Address updated successfully!')
        return redirect('myapp:addresses')
    
    context = {'address': address}
    return render(request, 'myapp/edit_address.html', context)


@login_required
def delete_address(request, address_id):
    """Delete a delivery address"""
    if request.method == 'POST':
        address = get_object_or_404(DeliveryAddress, id=address_id, user=request.user)
        address.is_active = False
        address.save()
        messages.success(request, 'Address deleted successfully!')
    
    return redirect('myapp:addresses')


@login_required
def set_default_address(request, address_id):
    """Set an address as default"""
    if request.method == 'POST':
        address = get_object_or_404(DeliveryAddress, id=address_id, user=request.user)
        address.is_default = True
        address.save()
        messages.success(request, 'Default address updated!')
    
    return redirect('myapp:addresses')


# ===================== FAVORITES VIEWS =====================

@login_required
def favorites_view(request):
    """View user's favorites"""
    favorites = FavoriteItem.objects.filter(user=request.user).select_related('item')
    context = {
        'favorites': favorites,
    }
    return render(request, 'myapp/favorites.html', context)


@login_required
def add_to_favorites(request, item_id):
    """Add item to favorites"""
    if request.method == 'POST' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        item = get_object_or_404(Item, id=item_id)
        
        favorite, created = FavoriteItem.objects.get_or_create(
            user=request.user,
            item=item
        )
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if created:
                return JsonResponse({
                    'success': True, 
                    'message': f'{item.item_name} added to favorites!',
                    'added': True
                })
            else:
                return JsonResponse({
                    'success': True, 
                    'message': f'{item.item_name} is already in favorites',
                    'added': False
                })
        
        return redirect('myapp:favorites')
    
    return redirect('myapp:index')


@login_required
def remove_from_favorites(request, item_id):
    """Remove item from favorites"""
    if request.method == 'POST' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        item = get_object_or_404(Item, id=item_id)
        FavoriteItem.objects.filter(user=request.user, item=item).delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True, 
                'message': f'{item.item_name} removed from favorites'
            })
        
        return redirect('myapp:favorites')
    
    return redirect('myapp:favorites')


@login_required
def check_favorite(request, item_id):
    """Check if item is in user's favorites"""
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        is_favorite = FavoriteItem.objects.filter(user=request.user, item_id=item_id).exists()
        return JsonResponse({'is_favorite': is_favorite})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


# ===================== ORDER TRACKING VIEWS =====================

@login_required
def order_tracking_view(request, order_id):
    """Track order status"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    context = {
        'order': order,
        'status_history': order.status_history.all(),
    }
    return render(request, 'myapp/order_tracking.html', context)


@login_required
def my_orders_view(request):
    """View all user orders"""
    orders = Order.objects.filter(user=request.user).prefetch_related('order_items', 'order_items__item')
    context = {
        'orders': orders,
    }
    return render(request, 'myapp/my_orders.html', context)


@login_required
def reorder_items(request, order_id):
    """Reorder items from a previous order"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if request.method == 'POST':
        cart = get_or_create_cart(request)
        
        for order_item in order.order_items.all():
            if order_item.item.is_available:
                cart_item, created = CartItem.objects.get_or_create(
                    cart=cart,
                    item=order_item.item,
                    defaults={'quantity': order_item.quantity}
                )
                
                if not created:
                    cart_item.quantity += order_item.quantity
                    cart_item.save()
        
        messages.success(request, 'Items added to cart from your previous order!')
        return redirect('myapp:cart')
    
    return redirect('myapp:my_orders')


# ===================== RECENTLY VIEWED VIEWS =====================

def get_recently_viewed(request):
    """Get recently viewed items"""
    if request.user.is_authenticated:
        items = RecentlyViewed.objects.filter(user=request.user).select_related('item')[:10]
    else:
        session_key = request.session.session_key
        items = RecentlyViewed.objects.filter(session_key=session_key).select_related('item')[:10] if session_key else []
    
    return items


def add_to_recently_viewed(request, item_id):
    """Add item to recently viewed"""
    item = get_object_or_404(Item, id=item_id)
    
    if request.user.is_authenticated:
        # Remove existing entry if any
        RecentlyViewed.objects.filter(user=request.user, item=item).delete()
        # Add new entry
        RecentlyViewed.objects.create(user=request.user, item=item)
    else:
        session_key = request.session.session_key
        if session_key:
            RecentlyViewed.objects.filter(session_key=session_key, item=item).delete()
            RecentlyViewed.objects.create(session_key=session_key, item=item)


# ===================== CATEGORY VIEWS =====================

def category_list(request):
    """List all food categories"""
    categories = FoodCategory.objects.filter(is_active=True)
    context = {
        'categories': categories,
    }
    return render(request, 'myapp/categories.html', context)


def category_detail(request, category_slug):
    """View items in a specific category"""
    category = get_object_or_404(FoodCategory, slug=category_slug, is_active=True)
    items = Item.objects.filter(
        categories__category=category,
        is_available=True,
        is_deleted=False
    ).distinct()
    
    context = {
        'category': category,
        'items': items,
    }
    return render(request, 'myapp/category_detail.html', context)


# ===================== POPULAR ITEMS & SPECIALS =====================

def popular_items(request):
    """View popular items"""
    # Get items with popular tag
    popular_tag = ItemTag.objects.filter(tag_type='popular', is_active=True).first()
    
    if popular_tag:
        items = Item.objects.filter(
            tags__tag=popular_tag,
            is_available=True,
            is_deleted=False
        ).distinct()
    else:
        # Fallback: items with highest rating
        items = Item.objects.filter(
            is_available=True,
            is_deleted=False
        ).order_by('-rating')[:12]
    
    context = {
        'items': items,
        'title': 'Popular Items',
    }
    return render(request, 'myapp/popular_items.html', context)


def special_items(request):
    """View chef's special items"""
    special_tag = ItemTag.objects.filter(tag_type='special', is_active=True).first()
    
    if special_tag:
        items = Item.objects.filter(
            tags__tag=special_tag,
            is_available=True,
            is_deleted=False
        ).distinct()
    else:
        items = []
    
    context = {
        'items': items,
        'title': "Chef's Special",
    }
    return render(request, 'myapp/special_items.html', context)


def new_arrivals(request):
    """View new arrival items"""
    new_tag = ItemTag.objects.filter(tag_type='new', is_active=True).first()
    
    if new_tag:
        items = Item.objects.filter(
            tags__tag=new_tag,
            is_available=True,
            is_deleted=False
        ).distinct()
    else:
        # Fallback: most recent items
        items = Item.objects.filter(
            is_available=True,
            is_deleted=False
        ).order_by('-created_at')[:12]
    
    context = {
        'items': items,
        'title': 'New Arrivals',
    }
    return render(request, 'myapp/new_arrivals.html', context)


# ===================== RESTAURANT VIEWS =====================

def restaurant_list(request):
    """List all restaurants with filtering and sorting"""
    from .models import Cuisine, RestaurantProfile
    
    # Get filters
    cuisine_filter = request.GET.get('cuisine', '')
    search_query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', 'rating')
    
    # Base queryset - only active restaurants
    restaurants = RestaurantProfile.objects.filter(is_active=True)
    
    # Apply search filter
    if search_query:
        restaurants = restaurants.filter(
            models.Q(restaurant_name__icontains=search_query) |
            models.Q(description__icontains=search_query) |
            models.Q(city__icontains=search_query)
        )
    
    # Apply cuisine filter
    if cuisine_filter:
        restaurants = restaurants.filter(cuisines__slug=cuisine_filter)
    
    # Apply sorting
    if sort_by == 'rating':
        restaurants = restaurants.order_by('-rating', '-total_orders')
    elif sort_by == 'delivery':
        restaurants = restaurants.order_by('prep_time_minutes', 'delivery_time_minutes')
    elif sort_by == 'orders':
        restaurants = restaurants.order_by('-total_orders')
    elif sort_by == 'name':
        restaurants = restaurants.order_by('restaurant_name')
    
    # Get all cuisines for filter
    cuisines = Cuisine.objects.filter(is_active=True)[:10]
    
    context = {
        'restaurants': restaurants,
        'cuisines': cuisines,
    }
    return render(request, 'myapp/restaurant_list.html', context)


def restaurant_detail(request, slug):
    """View restaurant details and menu"""
    from .models import Cuisine, RestaurantProfile, RestaurantOffer
    
    restaurant = get_object_or_404(RestaurantProfile, slug=slug, is_active=True)
    
    # Get items from this restaurant's user
    items = Item.objects.filter(
        user_name=restaurant.user,
        is_available=True,
        is_deleted=False
    )
    
    # Get active offers
    from django.utils import timezone
    offers = restaurant.offers.filter(
        is_active=True,
        start_date__lte=timezone.now(),
        end_date__gte=timezone.now()
    )
    
    context = {
        'restaurant': restaurant,
        'items': items,
        'offers': offers,
    }
    return render(request, 'myapp/restaurant_detail.html', context)


@login_required
def add_restaurant_review(request, restaurant_id):
    """Add a review for a restaurant"""
    from .models import RestaurantReview
    
    restaurant = get_object_or_404(RestaurantProfile, id=restaurant_id)
    
    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        title = request.POST.get('title', '').strip()
        comment = request.POST.get('comment', '').strip()
        food_rating = int(request.POST.get('food_rating', rating))
        delivery_rating = int(request.POST.get('delivery_rating', rating))
        
        # Check if user already reviewed this restaurant
        existing_review = RestaurantReview.objects.filter(
            restaurant=restaurant, 
            user=request.user
        ).first()
        
        if existing_review:
            existing_review.rating = rating
            existing_review.title = title
            existing_review.comment = comment
            existing_review.food_rating = food_rating
            existing_review.delivery_rating = delivery_rating
            existing_review.save()
            messages.success(request, 'Your review has been updated!')
        else:
            RestaurantReview.objects.create(
                restaurant=restaurant,
                user=request.user,
                rating=rating,
                title=title,
                comment=comment,
                food_rating=food_rating,
                delivery_rating=delivery_rating,
                is_verified_purchase=True
            )
            messages.success(request, 'Thank you for your review!')
        
        return redirect('myapp:restaurant_detail', slug=restaurant.slug)
    
    return redirect('myapp:restaurant_detail', slug=restaurant.slug)


# ===================== CHECKOUT VIEWS =====================

@login_required
def checkout_view(request):
    """Checkout page - select address and place order"""
    from .models import DeliveryAddress, RestaurantProfile, CartItem
    
    # Get user's saved addresses
    addresses = DeliveryAddress.objects.filter(
        user=request.user, 
        is_active=True
    ).order_by('-is_default', '-created_at')
    
    # Get cart
    cart = get_or_create_cart(request)
    cart_items = cart.items.select_related('item', 'item__user_name')
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty!')
        return redirect('myapp:cart')
    
    # Get restaurant info from cart items
    restaurants = {}
    for cart_item in cart_items:
        restaurant_user = cart_item.item.user_name
        if restaurant_user.id not in restaurants:
            try:
                restaurant = RestaurantProfile.objects.get(user=restaurant_user)
                restaurants[restaurant_user.id] = {
                    'restaurant': restaurant,
                    'items': [],
                    'subtotal': 0
                }
            except RestaurantProfile.DoesNotExist:
                continue
        
        restaurants[restaurant_user.id]['items'].append(cart_item)
        restaurants[restaurant_user.id]['subtotal'] += cart_item.get_discounted_subtotal()
    
    # Calculate delivery fees and totals
    total_delivery_fee = 0
    for restaurant_id, data in restaurants.items():
        delivery_fee = data['restaurant'].get_delivery_fee(data['subtotal'])
        total_delivery_fee += delivery_fee
        data['delivery_fee'] = delivery_fee
    
    context = {
        'addresses': addresses,
        'cart': cart,
        'cart_items': cart_items,
        'restaurants': restaurants,
        'total_delivery_fee': total_delivery_fee,
    }
    return render(request, 'myapp/checkout.html', context)


@login_required
def place_order(request):
    """Place order without payment"""
    from .models import OrderDeliveryAddress, RestaurantProfile
    
    if request.method == 'POST':
        address_id = request.POST.get('address')
        delivery_instructions = request.POST.get('delivery_instructions', '').strip()
        
        # Get address
        address = get_object_or_404(DeliveryAddress, id=address_id, user=request.user)
        
        # Get cart
        cart = get_or_create_cart(request)
        cart_items = cart.items.select_related('item', 'item__user_name')
        
        if not cart_items:
            messages.warning(request, 'Your cart is empty!')
            return redirect('myapp:cart')
        
        # Calculate total with delivery fee
        subtotal = cart.subtotal
        discount = cart.discount_amount
        
        # Get delivery fee from restaurant
        delivery_fee = 0
        if cart_items:
            first_item = cart_items.first()
            try:
                restaurant = RestaurantProfile.objects.get(user=first_item.item.user_name)
                delivery_fee = restaurant.get_delivery_fee(subtotal)
            except RestaurantProfile.DoesNotExist:
                pass
        
        total = subtotal - discount + delivery_fee
        
        # Get payment method
        payment_method = request.POST.get('payment_method', 'cod')
        
        # Get tip amount
        tip_amount = 0
        custom_tip = request.POST.get('custom_tip', '').strip()
        if custom_tip:
            try:
                tip_amount = float(custom_tip)
            except ValueError:
                tip_amount = 0
        else:
            tip_amount = float(request.POST.get('tip_amount', 0))
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            total_price=total + tip_amount,
            status='pending',
            payment_method=payment_method
        )
        
        # Add order items
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                item=cart_item.item,
                quantity=cart_item.quantity,
                price_at_order=cart_item.item.item_price
            )
        
        # Save delivery address
        OrderDeliveryAddress.objects.create(
            order=order,
            full_name=address.full_name,
            phone_number=address.phone_number,
            address_line1=address.address_line1,
            address_line2=address.address_line2,
            city=address.city,
            state=address.state,
            postal_code=address.postal_code,
            landmark=address.landmark,
            delivery_instructions=delivery_instructions
        )
        
        # Clear cart
        cart.items.all()
        cart.coupon = None
        cart.coupon_discount_percent = 0
        cart.save()
        
        # Update restaurant order count
        for cart_item in cart_items:
            try:
                restaurant = RestaurantProfile.objects.get(user=cart_item.item.user_name)
                restaurant.total_orders += 1
                restaurant.save()
            except RestaurantProfile.DoesNotExist:
                pass
        
        messages.success(request, f'Order #{order.id} placed successfully!')
        return redirect('myapp:order_confirmation', order_id=order.id)
    
    return redirect('myapp:checkout')


@login_required
def order_confirmation(request, order_id):
    """Order confirmation page"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    context = {
        'order': order,
    }
    return render(request, 'myapp/order_confirmation.html', context)
