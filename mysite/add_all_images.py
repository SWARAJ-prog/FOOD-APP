import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

# Map ALL item names to food image URLs
item_images = {
    # Original items
    "PIZZA": "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?w=500&q=80",
    "SPAGHETTI": "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=500&q=80",
    "FRAPPUCCINO": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=500&q=80",
    "CHEESE-BURGER": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=500&q=80",
    "CAESAR SALAD": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=500&q=80",
    "CHICKEN TACOS": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=500&q=80",
    "SUSHI PLATTER": "https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=500&q=80",
    "PASTA ALFREDO": "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=500&q=80",
    "FALAFEL WRAP": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=500&q=80",
    "PAD THAI": "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=500&q=80",
    "FRENCH FRIES": "https://images.unsplash.com/photo-1576107232684-1279f1dd4e44?w=500&q=80",
    "BURGER": "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=500&q=80",
    "VEGGIE BURGER": "https://images.unsplash.com/photo-1585238341710-4b0e97e13810?w=500&q=80",
    "RAMEN BOWL": "https://images.unsplash.com/photo-1612874742237-6526221fcf4f?w=500&q=80",
    "GREEK SALAD": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=500&q=80",
    "BBQ RIBS": "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=500&q=80",
    "SHAWARMA": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=500&q=80",
    "PANCAKES": "https://images.unsplash.com/photo-1543339308-43e59d17fc39?w=500&q=80",
    "MUTTON BIRYANI": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=500&q=80",
    "SPRING ROLLS": "https://images.unsplash.com/photo-1609599810694-3b5c5ea4a11d?w=500&q=80",
    "FISH & CHIPS": "https://images.unsplash.com/photo-1580959375944-abd7e991e971?w=500&q=80",
    "ICE CREAME SUNDAE": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=500&q=80",
    
    # New items
    "Garlic Naan": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=500&q=80",
    "Tikka Masala Curry": "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=500&q=80",
    "Samosa": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=500&q=80",
    "Biryani Rice": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=500&q=80",
    "Chaat Aloo": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=500&q=80",
    "Paneer Tikka": "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=500&q=80",
    "Tandoori Chicken": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=500&q=80",
    "Dosa": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=500&q=80",
    "Idli": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=500&q=80",
    "Chutney Mix": "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=500&q=80",
    "Momo Dumplings": "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=500&q=80",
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

print(f"\n✅ Added/Updated images for {updated_count} items!")
print(f"Total items in db: {Item.objects.count()}")
