from rest_framework import serializers
from .models import Item, Order, OrderItem, Cart, CartItem
from django.contrib.auth.models import User
from .models import Review, DeliveryAddress, FoodCategory, ItemTag, OrderDeliveryAddress, OrderStatusHistory, FavoriteItem, RecentlyViewed


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class ItemSerializer(serializers.ModelSerializer):
    user_name = UserSerializer(read_only=True)  # Read-only field to display the username of the owner
    class Meta:
        model = Item
        fields = ['id', 'user_name', 'item_name', 'item_desc', 'item_price', 'item_image', 'dietary_type', 'created_at']
        
    def validate_item_price(self,value):
        if value < 0:
            raise serializers.ValidationError("Price must be a positive number.")
        return value

    def validate(self, data):

        dietary_type = data.get('dietary_type')
        if dietary_type not in ['veg', 'non-veg', 'vegan']:
            raise serializers.ValidationError("Dietary type must be either 'veg', 'non-veg', or 'vegan'.")
            
        elif data['item_price'] is not None and data['item_price'] < 0:
            raise serializers.ValidationError("Item price must be a positive number.")
            
        elif data['item_name'] == data['item_desc']:
            raise serializers.ValidationError("Item name and description cannot be the same.")
        
        return data


# ===================== CART SERIALIZERS =====================

class CartItemSerializer(serializers.ModelSerializer):
    """Serializer for CartItem model"""
    item_name = serializers.CharField(source='item.item_name', read_only=True)
    item_price = serializers.DecimalField(source='item.item_price', max_digits=6, decimal_places=2, read_only=True)
    item_image = serializers.URLField(source='item.item_image', read_only=True)
    
    class Meta:
        model = CartItem
        fields = ['id', 'item', 'item_name', 'item_price', 'item_image', 'quantity', 'subtotal']


class CartSerializer(serializers.ModelSerializer):
    """Serializer for Cart model with items"""
    items = CartItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = Cart
        fields = ['id', 'items', 'subtotal', 'coupon', 'coupon_discount_percent', 'discount_amount', 'total', 'total_items']


# ===================== ORDER SERIALIZERS =====================

class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for OrderItem model"""
    item_name = serializers.CharField(source='item.item_name', read_only=True)
    item_price = serializers.DecimalField(source='item.item_price', max_digits=6, decimal_places=2, read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'item', 'item_name', 'item_price', 'quantity', 'price_at_order', 'subtotal']


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for Order model"""
    user = UserSerializer(read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    order_items = serializers.ListField(
        child=serializers.DictField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Order
        fields = ['id', 'user', 'items', 'order_items', 'total_price', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        """Create order with order items"""
        order_items_data = validated_data.pop('order_items', [])
        user = self.context['request'].user
        
        # Calculate total price from order items
        total_price = 0
        order = Order.objects.create(user=user, total_price=0, **validated_data)
        
        for item_data in order_items_data:
            item_id = item_data.get('item_id')
            quantity = item_data.get('quantity', 1)
            
            from .models import Item
            try:
                item = Item.objects.get(id=item_id)
                price_at_order = item.item_price
                total_price += price_at_order * quantity
                
                OrderItem.objects.create(
                    order=order,
                    item=item,
                    quantity=quantity,
                    price_at_order=price_at_order
                )
            except Item.DoesNotExist:
                pass
        
        order.total_price = total_price
        order.save()
        
        return order


# ===================== NEW FEATURES SERIALIZERS =====================

# ===================== REVIEW SERIALIZERS =====================

class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for Review model"""
    user = UserSerializer(read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)
    item_name = serializers.CharField(source='item.item_name', read_only=True)
    helpful_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Review
        fields = [
            'id', 'item', 'item_name', 'user', 'user_name', 'rating', 
            'title', 'comment', 'is_verified_purchase', 'helpful_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'helpful_count', 'created_at', 'updated_at']
    
    def get_helpful_count(self, obj):
        return obj.helpful_users.count()


class ReviewCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating reviews"""
    class Meta:
        model = Review
        fields = ['item', 'rating', 'title', 'comment']
    
    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5")
        return value


# ===================== DELIVERY ADDRESS SERIALIZERS =====================

class DeliveryAddressSerializer(serializers.ModelSerializer):
    """Serializer for DeliveryAddress model"""
    class Meta:
        model = DeliveryAddress
        fields = [
            'id', 'address_type', 'full_name', 'phone_number', 'alternate_phone',
            'address_line1', 'address_line2', 'city', 'state', 'postal_code',
            'country', 'landmark', 'delivery_instructions', 'is_default',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)


# ===================== FOOD CATEGORY SERIALIZERS =====================

class FoodCategorySerializer(serializers.ModelSerializer):
    """Serializer for FoodCategory model"""
    item_count = serializers.SerializerMethodField()
    
    class Meta:
        model = FoodCategory
        fields = [
            'id', 'name', 'slug', 'description', 'icon', 'image',
            'is_active', 'display_order', 'item_count', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_item_count(self, obj):
        return obj.get_item_count()


# ===================== ITEM TAG SERIALIZERS =====================

class ItemTagSerializer(serializers.ModelSerializer):
    """Serializer for ItemTag model"""
    class Meta:
        model = ItemTag
        fields = ['id', 'name', 'slug', 'tag_type', 'color', 'icon', 'is_active']
        read_only_fields = ['id']


# ===================== ORDER ENHANCEMENT SERIALIZERS =====================

class OrderDeliveryAddressSerializer(serializers.ModelSerializer):
    """Serializer for OrderDeliveryAddress"""
    class Meta:
        model = OrderDeliveryAddress
        fields = [
            'id', 'full_name', 'phone_number', 'address_line1', 'address_line2',
            'city', 'state', 'postal_code', 'landmark', 'delivery_instructions'
        ]


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    """Serializer for OrderStatusHistory"""
    updated_by_name = serializers.CharField(source='updated_by.username', read_only=True)
    
    class Meta:
        model = OrderStatusHistory
        fields = ['id', 'status', 'notes', 'updated_by', 'updated_by_name', 'created_at']
        read_only_fields = ['id', 'created_at']


class OrderDetailSerializer(serializers.ModelSerializer):
    """Enhanced order serializer with delivery address and status history"""
    user = UserSerializer(read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    delivery_address = OrderDeliveryAddressSerializer(read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'user', 'items', 'total_price', 'status', 'created_at', 
            'updated_at', 'delivery_address', 'status_history'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


# ===================== FAVORITES SERIALIZERS =====================

class FavoriteItemSerializer(serializers.ModelSerializer):
    """Serializer for FavoriteItem model"""
    item_name = serializers.CharField(source='item.item_name', read_only=True)
    item_price = serializers.DecimalField(source='item.item_price', max_digits=6, decimal_places=2, read_only=True)
    item_image = serializers.URLField(source='item.item_image', read_only=True)
    item_rating = serializers.DecimalField(source='item.rating', max_digits=2, decimal_places=1, read_only=True)
    
    class Meta:
        model = FavoriteItem
        fields = ['id', 'item', 'item_name', 'item_price', 'item_image', 'item_rating', 'added_at']
        read_only_fields = ['id', 'user', 'added_at']
    
    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)


# ===================== RECENTLY VIEWED SERIALIZERS =====================

class RecentlyViewedSerializer(serializers.ModelSerializer):
    """Serializer for RecentlyViewed model"""
    item_name = serializers.CharField(source='item.item_name', read_only=True)
    item_price = serializers.DecimalField(source='item.item_price', max_digits=6, decimal_places=2, read_only=True)
    item_image = serializers.URLField(source='item.item_image', read_only=True)
    
    class Meta:
        model = RecentlyViewed
        fields = ['id', 'item', 'item_name', 'item_price', 'item_image', 'viewed_at']
        read_only_fields = ['id', 'viewed_at']
