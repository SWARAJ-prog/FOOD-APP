import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

# Update all items with Indian Rupee pricing
# Using approximately 1 USD = 83 INR, adjusted for restaurant pricing

item_prices = {
    "Margherita Pizza": 350,
    "Pepperoni Pizza": 400,
    "Vegetarian Pizza": 320,
    "BBQ Chicken Pizza": 450,
    "Garlic Naan": 120,
    "Tikka Masala Curry": 480,
    "Samosa": 60,
    "Biryani Rice": 450,
    "Chaat Aloo": 150,
    "Paneer Tikka": 380,
    "Tandoori Chicken": 480,
    "Dosa": 200,
    "Idli": 150,
    "Chutney Mix": 100,
    "Momo Dumplings": 280,
    "Spring Rolls": 180,
    "Satay Skewers": 350,
    "Khao Pad Thai": 320,
    "Tom Yum Soup": 280,
    "Green Curry": 400,
    "Pad See Ew": 350,
    "Mango Sticky Rice": 220,
    "Roti Canai": 180,
    "Laksa": 380,
    "Vietnamese Pho": 350,
    "Pad Thai with Egg": 320,
    "Masala Dosa": 280,
    "Butter Chicken": 480,
    "Chana Masala": 320,
    "Fish Curry": 520,
    "Vegetable Momos": 250,
    "Singalong Rice": 300,
}

updated_count = 0
for item_name, price in item_prices.items():
    items = Item.objects.filter(item_name=item_name)
    if items.exists():
        items.update(item_price=price)
        updated_count += 1

print(f"✅ Updated {updated_count} items with INR prices! All prices now in ₹")
print(f"Total items: {Item.objects.count()}")
