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
