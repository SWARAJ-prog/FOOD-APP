import random
import string
import csv
from django.contrib import admin
from django import forms
from django.http import HttpResponse
from django.utils import timezone
from .models import Item, Coupon
from .models import Review, DeliveryAddress, FoodCategory, ItemTag
from .models import FavoriteItem, RecentlyViewed, OrderStatusHistory


class BulkCouponForm(forms.Form):
    """Form for bulk coupon creation"""
    quantity = forms.IntegerField(
        min_value=1, 
        max_value=100, 
        initial=5,
        help_text="Number of coupons to generate (max 100)"
    )
    discount_percent = forms.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        initial=6.50,
        help_text="Discount percentage for all generated coupons"
    )
    prefix = forms.CharField(
        max_length=3, 
        required=False,
        help_text="Optional prefix for coupon codes (e.g., 'SUMMER' → SUMMER-A1B2C)"
    )


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_percent', 'is_active', 'is_used', 'created_by', 'created_at', 'used_at']
    list_filter = ['is_active', 'is_used', 'created_at']
    search_fields = ['code', 'created_by__username']
    readonly_fields = ['created_at', 'used_at', 'code']
    list_editable = ['is_active']
    actions = ['generate_random_coupons', 'export_unused_coupons', 'deactivate_selected', 'activate_selected']
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Editing an existing object
            return ['code', 'created_by', 'created_at', 'used_at']
        # When creating new coupon, allow manual code entry or auto-generation
        return ['created_at', 'used_at']
    
    def save_model(self, request, obj, form, change):
        """Auto-generate code if not provided during creation"""
        if not change and not obj.code:  # New coupon without code
            obj.code = self._generate_unique_code()
        if not change:  # New coupon
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def _generate_unique_code(self, prefix=''):
        """Generate a unique random coupon code"""
        while True:
            # Generate 5 random alphanumeric characters
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
            if prefix:
                code = f"{prefix}-{code}"
            # Check if code already exists
            if not Coupon.objects.filter(code=code).exists():
                return code
    
    @admin.action(description='Generate random coupons')
    def generate_random_coupons(self, request, queryset):
        """Admin action to bulk generate random coupon codes"""
        from django.shortcuts import render, redirect
        from django.contrib import messages
        
        if 'apply' in request.POST:
            form = BulkCouponForm(request.POST)
            if form.is_valid():
                quantity = form.cleaned_data['quantity']
                discount = form.cleaned_data['discount_percent']
                prefix = form.cleaned_data['prefix']
                
                created_codes = []
                for _ in range(quantity):
                    code = self._generate_unique_code(prefix)
                    coupon = Coupon.objects.create(
                        code=code,
                        discount_percent=discount,
                        is_active=True,
                        created_by=request.user
                    )
                    created_codes.append(code)
                
                messages.success(request, f'Successfully created {quantity} coupons: {", ".join(created_codes)}')
                return redirect(request.get_full_path())
        else:
            form = BulkCouponForm()
        
        return render(request, 'admin/bulk_coupon_form.html', {
            'form': form,
            'title': 'Generate Random Coupons',
            'action': 'Generate',
        })
    
    @admin.action(description='Export unused coupons to CSV')
    def export_unused_coupons(self, request, queryset):
        """Export unused coupon codes to CSV file"""
        # Filter to only unused and active coupons from queryset
        unused_coupons = queryset.filter(is_used=False, is_active=True)
        
        if not unused_coupons.exists():
            from django.contrib import messages
            messages.warning(request, 'No unused coupons found in selection.')
            return None
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="unused_coupons_{timezone.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Code', 'Discount %', 'Created At', 'Created By'])
        
        for coupon in unused_coupons:
            writer.writerow([
                coupon.code,
                coupon.discount_percent,
                coupon.created_at.strftime('%Y-%m-%d %H:%M'),
                coupon.created_by.username if coupon.created_by else 'Unknown'
            ])
        
        return response
    
    @admin.action(description='Deactivate selected coupons')
    def deactivate_selected(self, request, queryset):
        """Bulk deactivate coupons"""
        count = queryset.update(is_active=False)
        from django.contrib import messages
        messages.success(request, f'{count} coupons deactivated.')
    
    @admin.action(description='Activate selected coupons')
    def activate_selected(self, request, queryset):
        """Bulk activate coupons"""
        count = queryset.update(is_active=True)
        from django.contrib import messages
        messages.success(request, f'{count} coupons activated.')


admin.site.register(Item)


# ===================== NEW FEATURES ADMIN =====================

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['item', 'user', 'rating', 'is_verified_purchase', 'helpful_count', 'created_at']
    list_filter = ['rating', 'is_verified_purchase', 'created_at']
    search_fields = ['item__item_name', 'user__username', 'comment']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(DeliveryAddress)
class DeliveryAddressAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'user', 'address_type', 'city', 'state', 'is_default', 'is_active']
    list_filter = ['address_type', 'is_default', 'is_active', 'city', 'state']
    search_fields = ['full_name', 'user__username', 'address_line1', 'city']
    list_editable = ['is_default', 'is_active']


@admin.register(FoodCategory)
class FoodCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'display_order', 'is_active', 'get_item_count']
    list_editable = ['display_order', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'description']


@admin.register(ItemTag)
class ItemTagAdmin(admin.ModelAdmin):
    list_display = ['name', 'tag_type', 'icon', 'color', 'is_active']
    list_editable = ['icon', 'color', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'tag_type']


@admin.register(FavoriteItem)
class FavoriteItemAdmin(admin.ModelAdmin):
    list_display = ['user', 'item', 'added_at']
    list_filter = ['added_at']
    search_fields = ['user__username', 'item__item_name']


@admin.register(RecentlyViewed)
class RecentlyViewedAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_key', 'item', 'viewed_at']
    list_filter = ['viewed_at']
    search_fields = ['user__username', 'item__item_name']


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['order', 'status', 'updated_by', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['order__id', 'status', 'notes']
