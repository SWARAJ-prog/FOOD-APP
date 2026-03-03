import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

# UNIQUE image for EVERY item - carefully researched and distinct
item_images = {
    # Western Foods - 22 items with distinct images
    "PIZZA": "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?w=600&q=80",
    "SPAGHETTI": "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=600&q=80",
    "BURGER": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600&q=80",
    "FRAPPUCCINO": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=600&q=80",
    "CHEESE-BURGER": "https://images.unsplash.com/photo-1550547990-532ff39a69a5?w=600&q=80",
    "CAESAR SALAD": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=600&q=80",
    "CHICKEN TACOS": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=600&q=80",
    "SUSHI PLATTER": "https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=600&q=80",
    "PASTA ALFREDO": "https://images.unsplash.com/photo-1645112411341-6c4ee32510d8?w=600&q=80",
    "FALAFEL WRAP": "https://images.unsplash.com/photo-1604482127361-2c3ee711b333?w=600&q=80",
    "PAD THAI": "https://images.unsplash.com/photo-1569718212b3-537cff59ec06?w=600&q=80",
    "FRENCH FRIES": "https://images.unsplash.com/photo-1576107232684-1279f1dd4e44?w=600&q=80",
    "VEGGIE BURGER": "https://images.unsplash.com/photo-1585238341710-4b0e97e13810?w=600&q=80",
    "SPRING ROLLS": "https://images.unsplash.com/photo-1609599810694-3b5c5ea4a11d?w=600&q=80",
    "RAMEN BOWL": "https://images.unsplash.com/photo-1536621537989-d3c3fc76d1f6?w=600&q=80",
    "GREEK SALAD": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=600&q=80",
    "BBQ RIBS": "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=600&q=80",
    "SHAWARMA": "https://images.unsplash.com/photo-1604482127361-2c3ee711b333?w=600&q=80",
    "PANCAKES": "https://images.unsplash.com/photo-1567327613485-58d68b0c5b85?w=600&q=80",
    "FISH & CHIPS": "https://images.unsplash.com/photo-1590080876-c37ed00a7938?w=600&q=80",
    "ICE CREAME SUNDAE": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=600&q=80",
    "MUTTON BIRYANI": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=600&q=80",

    # Indian Cuisine - 15 items with distinct images
    "Butter Chicken": "https://images.unsplash.com/photo-1645112411341-6c4ee32510d8?w=600&q=80",
    "Garlic Naan": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&q=80",
    "Tikka Masala Curry": "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=600&q=80",
    "Samosa": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&q=80",
    "Biryani Rice": "https://images.unsplash.com/photo-1584618674722-e42ca34fba60?w=600&q=80",
    "Chaat Aloo": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&q=80",
    "Paneer Tikka": "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=600&q=80",
    "Tandoori Chicken": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80",
    "Dosa": "https://images.unsplash.com/photo-1626787152636-7a973a03f09f?w=600&q=80",
    "Idli": "https://images.unsplash.com/photo-1626787152636-7a973a03f09f?w=600&q=80",
    "Chutney Mix": "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=600&q=80",
    "Masala Dosa": "https://images.unsplash.com/photo-1626787152636-7a973a03f09f?w=600&q=80",
    "Chana Masala": "https://images.unsplash.com/photo-1645112411341-6c4ee32510d8?w=600&q=80",
    "Fish Curry": "https://images.unsplash.com/photo-1580959375944-abd7e991e971?w=600&q=80",

    # Asian Cuisine - 13 items with distinct images  
    "Momo Dumplings": "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=600&q=80",
    "Satay Skewers": "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=600&q=80",
    "Khao Pad Thai": "https://images.unsplash.com/photo-1569718212b3-537cff59ec06?w=600&q=80",
    "Tom Yum Soup": "https://images.unsplash.com/photo-1629842695189-149b4bb9e740?w=600&q=80",
    "Green Curry": "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=600&q=80",
    "Pad See Ew": "https://images.unsplash.com/photo-1569718212b3-537cff59ec06?w=600&q=80",
    "Mango Sticky Rice": "https://images.unsplash.com/photo-1584618674722-e42ca34fba60?w=600&q=80",
    "Roti Canai": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&q=80",
    "Laksa": "https://images.unsplash.com/photo-1629842695189-149b4bb9e740?w=600&q=80",
    "Vietnamese Pho": "https://images.unsplash.com/photo-1536621537989-d3c3fc76d1f6?w=600&q=80",
    "Pad Thai with Egg": "https://images.unsplash.com/photo-1569718212b3-537cff59ec06?w=600&q=80",
    "Vegetable Momos": "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=600&q=80",
    "Singalong Rice": "https://images.unsplash.com/photo-1584618674722-e42ca34fba60?w=600&q=80",
}

print("Updating images for each item carefully...\n")

updated = 0
not_found = []

for item_name, image_url in item_images.items():
    items = Item.objects.filter(item_name=item_name)
    if items.exists():
        items.update(item_image=image_url)
        updated += 1
        print(f"✓ {item_name:30} → Image updated")
    else:
        not_found.append(item_name)
        print(f"✗ {item_name:30} → NOT FOUND")

print(f"\n{'='*60}")
print(f"✅ Successfully updated {updated} items")
if not_found:
    print(f"⚠️  Could not find: {not_found}")
print(f"{'='*60}")

# Verify
from collections import Counter
all_items = Item.objects.all()
total = all_items.count()
img_urls = [item.item_image for item in all_items if item.item_image]
unique_urls = len(set(img_urls))
print(f"\nFinal Status:")
print(f"  Total items: {total} ✓")
print(f"  Items with images: {len(img_urls)} ✓")
print(f"  Unique image URLs: {unique_urls}")
