import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

# Map item names to food image URLs (using free image sources)
item_images = {
    "Margherita Pizza": "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?w=500&q=80",
    "Pepperoni Pizza": "https://images.unsplash.com/photo-1628840042765-356cda07f4ee?w=500&q=80",
    "Vegetarian Pizza": "https://images.unsplash.com/photo-1521689611738-ee336b288e23?w=500&q=80",
    "BBQ Chicken Pizza": "https://images.unsplash.com/photo-1589985643958-11ece6575ca9?w=500&q=80",
    "Garlic Naan": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=500&q=80",
    "Tikka Masala Curry": "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=500&q=80",
    "Samosa": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=500&q=80",
    "Biryani Rice": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=500&q=80",
    "Chaat Aloo": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=500&q=80",
    "Paneer Tikka": "https://images.unsplash.com/photo-1599599810694-b500e0db3eg4?w=500&q=80",
    "Tandoori Chicken": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=500&q=80",
    "Dosa": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=500&q=80",
    "Idli": "https://images.unsplash.com/photo-1589985643958-11ece6575ca9?w=500&q=80",
    "Chutney Mix": "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=500&q=80",
    "Momo Dumplings": "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=500&q=80",
    "Spring Rolls": "https://images.unsplash.com/photo-1609599810694-3b5c5ea4a11d?w=500&q=80",
    "Satay Skewers": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=500&q=80",
    "Khao Pad Thai": "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=500&q=80",
    "Tom Yum Soup": "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=500&q=80",
    "Green Curry": "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=500&q=80",
    "Pad See Ew": "https://images.unsplash.com/photo-1612874742237-6526221fcf4f?w=500&q=80",
    "Mango Sticky Rice": "https://images.unsplash.com/photo-1604103442097-8cc5a8b3d1a1?w=500&q=80",
    "Roti Canai": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=500&q=80",
    "Laksa": "https://images.unsplash.com/photo-1612874742237-6526221fcf4f?w=500&q=80",
    "Vietnamese Pho": "https://images.unsplash.com/photo-1612874742237-6526221fcf4f?w=500&q=80",
    "Pad Thai with Egg": "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=500&q=80",
    "Masala Dosa": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=500&q=80",
    "Butter Chicken": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=500&q=80",
    "Chana Masala": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=500&q=80",
    "Fish Curry": "https://images.unsplash.com/photo-1580959375944-abd7e991e971?w=500&q=80",
    "Vegetable Momos": "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=500&q=80",
    "Singalong Rice": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=500&q=80",
}

updated_count = 0
for item_name, image_url in item_images.items():
    items = Item.objects.filter(item_name=item_name)
    if items.exists():
        items.update(item_image=image_url)
        updated_count += 1
        print(f"✓ {item_name}")

print(f"\n✅ Added images to {updated_count} items!")
