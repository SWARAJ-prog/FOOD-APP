from rest_framework import serializers
from .models import Item, Order, OrderItem, Cart, CartItem
from django.contrib.auth.models import User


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
