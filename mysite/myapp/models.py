from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from .managers import ItemManager
from django.utils import timezone
import uuid

# Create your models here.
class Item(models.Model):
    DIETARY_CHOICES = [
        ('veg', 'Vegetarian'),
        ('non_veg', 'Non-Vegetarian'),
        ('vegan', 'Vegan'),
    ]

    class Meta:
        indexes = [
            models.Index(fields=['user_name', 'item_price'], name='user_price_idx')
            ]
    def __str__(self):
        return self.item_name  +  ":"  +  str(self.item_price)

    def get_absolute_url(self):
        return reverse('myapp:index')
    
    def delete(self, using=None, keep_parents=False):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    user_name = models.ForeignKey(User, on_delete=models.CASCADE, default=1)
    item_name = models.CharField(max_length=100,db_index=True)
    item_desc = models.CharField()
    item_price = models.DecimalField(max_digits=6, decimal_places=2,db_index=True)
    item_image = models.URLField(max_length=5000, default='data:image/png;base64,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')
    item_image = models.ImageField(upload_to='item_images/', null=True, blank=True)
    dietary_type = models.CharField(max_length=10, choices=DIETARY_CHOICES, default='veg', db_index=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # New fields for detailed item information
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.5, help_text="Rating from 1-5")
    prep_time_minutes = models.IntegerField(default=15, help_text="Preparation time in minutes")
    cook_time_minutes = models.IntegerField(default=20, help_text="Cooking time in minutes")
    calories = models.IntegerField(default=300, help_text="Calories per serving")
    
    # Nutritional information
    protein_grams = models.DecimalField(max_digits=5, decimal_places=1, default=12.0, help_text="Protein in grams")
    carbs_grams = models.DecimalField(max_digits=5, decimal_places=1, default=35.0, help_text="Carbohydrates in grams")
    fat_grams = models.DecimalField(max_digits=5, decimal_places=1, default=8.0, help_text="Fat in grams")
    fiber_grams = models.DecimalField(max_digits=5, decimal_places=1, default=3.0, help_text="Fiber in grams")
    
    # Freshness indicator
    is_fresh = models.BooleanField(default=True, help_text="Whether the item is served fresh/hot")

    # Discount field - default 10% discount
    discount_percent = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=10.00,
        help_text="Discount percentage for this item"
    )

    is_deleted = models.BooleanField(default=False)  # New field to track soft deletion.
    deleted_at = models.DateTimeField(null=True, blank=True)  # Timestamp for when the item was soft deleted.

    objects = ItemManager()  # Use the custom manager.
    all_objects = models.Manager()  # Default manager to access all items, including deleted ones.

class Category(models.Model):
    name = models.CharField(max_length=100)
    added_on = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    # def get_absolute_url(self):
    #     return reverse('myapp:index')


# ===================== ORDER MODELS =====================

# Payment and Delivery choices for Order model
PAYMENT_METHOD_CHOICES = [
    ('cod', 'Cash on Delivery'),
    ('card', 'Card Payment'),
    ('upi', 'UPI'),
    ('wallet', 'Wallet'),
]

DELIVERY_TYPE_CHOICES = [
    ('delivery', 'Delivery'),
    ('pickup', 'Pickup'),
]

class Order(models.Model):
    """Order model to store order information"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    items = models.ManyToManyField(Item, through='OrderItem', related_name='orders')
    total_price = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cod')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"


class OrderItem(models.Model):
    """Individual items in an order"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price_at_order = models.DecimalField(max_digits=6, decimal_places=2)  # Price at the time of ordering
    
    def __str__(self):
        return f"{self.item.item_name} x {self.quantity} (Order #{self.order.id})"
    
    @property
    def subtotal(self):
        return self.price_at_order * self.quantity

# ===================== CART MODELS =====================

class Cart(models.Model):
    """Shopping cart model - one cart per user"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart', null=True, blank=True)
    session_key = models.CharField(max_length=40, null=True, blank=True)  # For guest users
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Coupon fields
    coupon = models.ForeignKey('Coupon', on_delete=models.SET_NULL, null=True, blank=True, related_name='carts')
    coupon_discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Applied coupon discount percentage")

    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        if self.user:
            return f"Cart of {self.user.username}"
        return f"Guest Cart {self.id}"
    
    @property
    def total_items(self):
        """Get total number of items in cart"""
        return sum(item.quantity for item in self.items.all())
    
    @property
    def subtotal(self):
        """Calculate subtotal (before discounts/tax)"""
        return sum(item.subtotal for item in self.items.all())
    
    @property
    def total(self):
        """Calculate total (after discounts)"""
        if self.coupon_discount_percent > 0:
            discount = (self.subtotal * self.coupon_discount_percent) / 100
            return self.subtotal - discount
        return self.subtotal  # Can add tax, delivery charges here
    
    @property
    def discount_amount(self):
        """Calculate discount amount from coupon"""
        if self.coupon_discount_percent > 0:
            return (self.subtotal * self.coupon_discount_percent) / 100
        return 0
    
    def apply_coupon(self, coupon):
        """Apply a coupon to this cart"""
        if coupon.can_use():
            self.coupon = coupon
            self.coupon_discount_percent = coupon.discount_percent
            self.save()
            return True
        return False
    
    def remove_coupon(self):
        """Remove applied coupon from cart"""
        self.coupon = None
        self.coupon_discount_percent = 0
        self.save()

    
    def get_total_with_discount(self, discount_percent=0):
        """Calculate total after discount"""
        if discount_percent > 0:
            discount = (self.subtotal * discount_percent) / 100
            return self.subtotal - discount
        return self.subtotal


class CartItem(models.Model):
    """Individual items in the cart"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-added_at']
        unique_together = ['cart', 'item']  # One entry per item per cart
    
    def __str__(self):
        return f"{self.item.item_name} x {self.quantity}"
    
    @property
    def subtotal(self):
        """Calculate subtotal for this line item"""
        return self.item.item_price * self.quantity
    
    def get_discounted_subtotal(self, discount_percent=0):
        """Calculate subtotal after discount"""
        if discount_percent > 0:
            discount = (self.subtotal * discount_percent) / 100
            return self.subtotal - discount
        return self.subtotal


class SavedForLater(models.Model):
    """Items saved for later - wishlist functionality"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_items', null=True, blank=True)
    session_key = models.CharField(max_length=40, null=True, blank=True)
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='saved_by_users')
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-added_at']
    
    def __str__(self):
        return f"{self.item.item_name} saved for later"


# ===================== COUPON MODEL =====================

class Coupon(models.Model):
    """Coupon codes for discounts - generated by admin, usable by anyone"""
    code = models.CharField(max_length=5, unique=True, db_index=True)  # 5 character alphanumeric
    discount_percent = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=6.50,
        help_text="Discount percentage (6-7%)"
    )
    is_active = models.BooleanField(default=True, help_text="Whether the coupon can be used")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_coupons')
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True, help_text="Timestamp when coupon was used")
    is_used = models.BooleanField(default=False, help_text="Whether the coupon has been used")
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.code} - {self.discount_percent}% off"
    
    def mark_as_used(self):
        """Mark coupon as used"""
        self.is_used = True
        self.used_at = timezone.now()
        self.save()
    
    def can_use(self):
        """Check if coupon can be used"""
        return self.is_active and not self.is_used


# ===================== NEW FEATURES MODELS =====================

# ===================== REVIEW & RATING SYSTEM =====================

class Review(models.Model):
    """Review and rating system for items"""
    RATING_CHOICES = [
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    ]
    
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveIntegerField(choices=RATING_CHOICES, default=5)
    title = models.CharField(max_length=200, blank=True, help_text="Review title")
    comment = models.TextField(blank=True, help_text="Review comment")
    is_verified_purchase = models.BooleanField(default=False, help_text="Whether user purchased this item")
    helpful_count = models.PositiveIntegerField(default=0, help_text="Number of users who found this helpful")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['item', 'user']  # One review per item per user
        indexes = [
            models.Index(fields=['item', '-created_at']),
            models.Index(fields=['user', '-created_at']),
        ]
    
    def __str__(self):
        return f"Review by {self.user.username} for {self.item.item_name} - {self.rating} stars"


class ReviewHelpful(models.Model):
    """Track which users found reviews helpful"""
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='helpful_users')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='helpful_reviews')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['review', 'user']  # One vote per user per review


# ===================== DELIVERY ADDRESS MANAGEMENT =====================

class DeliveryAddress(models.Model):
    """User delivery addresses"""
    ADDRESS_TYPE_CHOICES = [
        ('home', 'Home'),
        ('work', 'Work'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='delivery_addresses')
    address_type = models.CharField(max_length=20, choices=ADDRESS_TYPE_CHOICES, default='home')
    full_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    alternate_phone = models.CharField(max_length=15, blank=True)
    address_line1 = models.CharField(max_length=255, help_text="Street address, P.O. box")
    address_line2 = models.CharField(max_length=255, blank=True, help_text="Apartment, suite, unit, etc.")
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=10)
    country = models.CharField(max_length=100, default='India')
    landmark = models.CharField(max_length=200, blank=True, help_text="Nearby landmark")
    delivery_instructions = models.TextField(blank=True, help_text="Special delivery instructions")
    
    # Map/Location fields
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, help_text="Latitude coordinate")
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, help_text="Longitude coordinate")
    location_set = models.BooleanField(default=False, help_text="Whether location was set on map")
    
    is_default = models.BooleanField(default=False, help_text="Set as default address")
    is_active = models.BooleanField(default=True, help_text="Address is active for delivery")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-is_default', '-created_at']
    
    def __str__(self):
        return f"{self.full_name} - {self.address_line1}, {self.city}"
    
    def save(self, *args, **kwargs):
        # If this is being set as default, unset other defaults
        if self.is_default:
            DeliveryAddress.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


# ===================== ENHANCED CATEGORIES =====================

class FoodCategory(models.Model):
    """Enhanced food categories with icons and images"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, help_text="Emoji or icon class", default='🍽️')
    image = models.ImageField(upload_to='category_images/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0, help_text="Order in which to display")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['display_order', 'name']
        verbose_name_plural = 'Food Categories'
    
    def __str__(self):
        return self.name
    
    def get_item_count(self):
        """Get number of active items in this category"""
        return self.items.filter(is_available=True, is_deleted=False).count()


class ItemCategory(models.Model):
    """Many-to-many relationship between items and categories"""
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='categories')
    category = models.ForeignKey(FoodCategory, on_delete=models.CASCADE, related_name='items')
    
    class Meta:
        unique_together = ['item', 'category']


# ===================== ITEM TAGS (Popular, Special, etc.) =====================

class ItemTag(models.Model):
    """Tags for items like Popular, Chef's Special, New, etc."""
    TAG_TYPE_CHOICES = [
        ('popular', 'Popular'),
        ('special', "Chef's Special"),
        ('new', 'New Arrival'),
        ('spicy', 'Spicy'),
        ('bestseller', 'Best Seller'),
        ('limited', 'Limited Time'),
    ]
    
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=55, unique=True)
    tag_type = models.CharField(max_length=20, choices=TAG_TYPE_CHOICES, unique=True)
    color = models.CharField(max_length=20, default='#f97316', help_text="Hex color code")
    icon = models.CharField(max_length=20, default='🔥')
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name


class ItemTagAssociation(models.Model):
    """Many-to-many relationship between items and tags"""
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='tags')
    tag = models.ForeignKey(ItemTag, on_delete=models.CASCADE, related_name='items')
    
    class Meta:
        unique_together = ['item', 'tag']


# ===================== ORDER ENHANCEMENTS =====================

class OrderDeliveryAddress(models.Model):
    """Delivery address for a specific order"""
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='delivery_address')
    full_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=10)
    landmark = models.CharField(max_length=200, blank=True)
    delivery_instructions = models.TextField(blank=True)
    
    def __str__(self):
        return f"Delivery address for Order #{self.order.id}"


class OrderStatusHistory(models.Model):
    """Track order status changes"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=20)
    notes = models.TextField(blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.order.id} - {self.status} at {self.created_at}"


# ===================== FAVORITES/WISHLIST =====================

class FavoriteItem(models.Model):
    """User's favorite items - separate from saved for later"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='favorited_by')
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-added_at']
        unique_together = ['user', 'item']  # One favorite per item per user
    
    def __str__(self):
        return f"{self.user.username} - {self.item.item_name}"


# ===================== RECENTLY VIEWED =====================

class RecentlyViewed(models.Model):
    """Track recently viewed items"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recently_viewed', null=True, blank=True)
    session_key = models.CharField(max_length=40, null=True, blank=True)
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='recently_viewed_by')
    viewed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-viewed_at']
    
    def __str__(self):
        user_id = self.user.username if self.user else f"Session {self.session_key}"
        return f"{user_id} viewed {self.item.item_name}"


# ===================== CUISINE MODEL =====================

class Cuisine(models.Model):
    """Cuisine types for restaurants"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='🍽️')
    image = models.ImageField(upload_to='cuisine_images/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['display_order', 'name']
        verbose_name_plural = 'Cuisines'
    
    def __str__(self):
        return self.name
    
    def get_restaurant_count(self):
        """Get number of active restaurants with this cuisine"""
        return self.restaurants.filter(is_active=True).count()


# ===================== RESTAURANT PROFILE MODEL =====================

class RestaurantProfile(models.Model):
    """Restaurant/Seller profile model"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='restaurant_profile')
    restaurant_name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=210, unique=True)
    description = models.TextField(blank=True)
    
    # Contact Info
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    alternate_phone = models.CharField(max_length=20, blank=True)
    
    # Location
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=10)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Delivery Settings
    delivery_radius_km = models.DecimalField(max_digits=5, decimal_places=1, default=5.0, help_text="Delivery radius in KM")
    delivery_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0, help_text="Delivery fee in INR")
    minimum_order = models.DecimalField(max_digits=8, decimal_places=2, default=99, help_text="Minimum order amount")
    free_delivery_threshold = models.DecimalField(max_digits=8, decimal_places=2, default=500, help_text="Free delivery above this amount")
    
    # Timing
    prep_time_minutes = models.PositiveIntegerField(default=25, help_text="Average preparation time")
    delivery_time_minutes = models.PositiveIntegerField(default=30, help_text="Average delivery time")
    
    # Ratings
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0, help_text="Average rating")
    total_reviews = models.PositiveIntegerField(default=0)
    total_orders = models.PositiveIntegerField(default=0)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    is_open = models.BooleanField(default=True, help_text="Currently accepting orders")
    
    # Media
    logo = models.ImageField(upload_to='restaurant_logos/', null=True, blank=True)
    cover_image = models.ImageField(upload_to='restaurant_covers/', null=True, blank=True)
    
    # Cuisines
    cuisines = models.ManyToManyField(Cuisine, related_name='restaurants', blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-rating', '-total_orders']
    
    def __str__(self):
        return self.restaurant_name
    
    def get_absolute_url(self):
        return reverse('myapp:restaurant_detail', kwargs={'slug': self.slug})
    
    def get_total_delivery_time(self):
        """Get total estimated delivery time"""
        return self.prep_time_minutes + self.delivery_time_minutes
    
    def is_currently_open(self):
        """Check if restaurant is currently open based on timing"""
        from datetime import datetime, time
        now = datetime.now().time()
        today = now.weekday()
        
        # Get today's timing
        timing = self.timings.filter(day_of_week=today, is_closed=False).first()
        if not timing:
            return False
        
        # Check if within opening hours
        if timing.opening_time and timing.closing_time:
            open_time = timing.opening_time
            close_time = timing.closing_time
            
            # Handle overnight (e.g., 10 AM to 11 PM)
            if close_time > open_time:
                return open_time <= now <= close_time
            else:
                # Overnight (e.g., 10 AM to 2 AM)
                return now >= open_time or now <= close_time
        
        return True
    
    def get_delivery_fee(self, order_amount):
        """Calculate delivery fee based on order amount"""
        if order_amount >= self.free_delivery_threshold:
            return 0
        return self.delivery_fee
    
    def update_rating(self):
        """Update average rating from reviews"""
        from django.db.models import Avg
        result = self.reviews.aggregate(avg_rating=Avg('rating'))
        avg = result['avg_rating'] or 0
        self.rating = round(avg, 1)
        self.total_reviews = self.reviews.count()
        self.save()


# ===================== RESTAURANT TIMING MODEL =====================

class RestaurantTiming(models.Model):
    """Restaurant operating hours"""
    DAYS_OF_WEEK = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    restaurant = models.ForeignKey(RestaurantProfile, on_delete=models.CASCADE, related_name='timings')
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK)
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    is_closed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['day_of_week']
        unique_together = ['restaurant', 'day_of_week']
    
    def __str__(self):
        if self.is_closed:
            return f"{self.get_day_of_week_display()} - Closed"
        return f"{self.get_day_of_week_display()} - {self.opening_time} to {self.closing_time}"


# ===================== RESTAURANT REVIEW MODEL =====================

class RestaurantReview(models.Model):
    """Review and rating for restaurants"""
    RATING_CHOICES = [
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    ]
    
    restaurant = models.ForeignKey(RestaurantProfile, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='restaurant_reviews')
    order = models.ForeignKey('Order', on_delete=models.SET_NULL, null=True, blank=True, related_name='restaurant_reviews')
    rating = models.PositiveIntegerField(choices=RATING_CHOICES)
    title = models.CharField(max_length=200, blank=True)
    comment = models.TextField(blank=True)
    
    # Food & Service Ratings
    food_rating = models.PositiveIntegerField(choices=RATING_CHOICES, default=5)
    delivery_rating = models.PositiveIntegerField(choices=RATING_CHOICES, default=5)
    
    is_verified_purchase = models.BooleanField(default=False)
    helpful_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['restaurant', 'user']
    
    def __str__(self):
        return f"Review by {self.user.username} for {self.restaurant.restaurant_name} - {self.rating} stars"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update restaurant rating
        self.restaurant.update_rating()


class RestaurantReviewHelpful(models.Model):
    """Track which users found restaurant reviews helpful"""
    review = models.ForeignKey(RestaurantReview, on_delete=models.CASCADE, related_name='helpful_users')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='helpful_restaurant_reviews')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['review', 'user']


# ===================== RESTAURANT OFFERS MODEL =====================

class RestaurantOffer(models.Model):
    """Special offers from restaurants"""
    RESTAURANT = 'restaurant'
    PLATFORM = 'platform'
    OFFER_TYPE_CHOICES = [
        (RESTAURANT, 'Restaurant Offer'),
        (PLATFORM, 'Platform Offer'),
    ]
    
    restaurant = models.ForeignKey(RestaurantProfile, on_delete=models.CASCADE, related_name='offers', null=True, blank=True)
    offer_type = models.CharField(max_length=20, choices=OFFER_TYPE_CHOICES, default=RESTAURANT)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    code = models.CharField(max_length=20, unique=True, null=True, blank=True)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2)
    minimum_order = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    maximum_discount = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    usage_limit = models.PositiveIntegerField(null=True, blank=True)
    usage_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.discount_percent}% off"
    
    def is_valid(self):
        """Check if offer is currently valid"""
        from django.utils import timezone as tz
        now = tz.now()
        if not self.is_active:
            return False
        if now < self.start_date or now > self.end_date:
            return False
        if self.usage_limit and self.usage_count >= self.usage_limit:
            return False
        return True
    
    def calculate_discount(self, order_amount):
        """Calculate discount for given order amount"""
        if order_amount < self.minimum_order:
            return 0
        
        discount = (order_amount * self.discount_percent) / 100
        
        if self.maximum_discount:
            discount = min(discount, self.maximum_discount)
        
        return discount

