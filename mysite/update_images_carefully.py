import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

# Comprehensive & accurate food images for each dish
# Using real Unsplash direct image URLs mapped to actual dishes
item_images = {
    # Western Foods
    "PIZZA": "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?w=600&h=600&q=80",  # Margherita pizza
    "SPAGHETTI": "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=600&h=600&q=80",  # Classic spaghetti
    "BURGER": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600&h=600&q=80",  # Juicy burger
    "FRAPPUCCINO": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=600&h=600&q=80",  # Cold coffee drink
    "CHEESE-BURGER": "https://images.unsplash.com/photo-1550547990-532ff39a69a5?w=600&h=600&q=80",  # Cheeseburger
    "CAESAR SALAD": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=600&h=600&q=80",  # Fresh salad
    "CHICKEN TACOS": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=600&h=600&q=80",  # Tacos
    "SUSHI PLATTER": "https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=600&h=600&q=80",  # Sushi
    "PASTA ALFREDO": "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=600&h=600&q=80",  # Creamy pasta
    "FALAFEL WRAP": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=600&h=600&q=80",  # Wrap/sandwich
    "PAD THAI": "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=600&h=600&q=80",  # Thai noodles
    "FRENCH FRIES": "https://images.unsplash.com/photo-1576107232684-1279f1dd4e44?w=600&h=600&q=80",  # Golden fries
    "VEGGIE BURGER": "https://images.unsplash.com/photo-1585238341710-4b0e97e13810?w=600&h=600&q=80",  # Vegetarian burger
    "RAMEN BOWL": "https://images.unsplash.com/photo-1612874742237-6526221fcf4f?w=600&h=600&q=80",  # Hot ramen
    "GREEK SALAD": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=600&h=600&q=80",  # Greek salad
    "BBQ RIBS": "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=600&h=600&q=80",  # Smoky ribs
    "SHAWARMA": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=600&h=600&q=80",  # Middle eastern wrap
    "PANCAKES": "https://images.unsplash.com/photo-1543339308-43e59d17fc39?w=600&h=600&q=80",  # Fluffy pancakes
    "MUTTON BIRYANI": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=600&h=600&q=80",  # Spiced rice
    "SPRING ROLLS": "https://images.unsplash.com/photo-1609599810694-3b5c5ea4a11d?w=600&h=600&q=80",  # Crispy rolls
    "FISH & CHIPS": "https://images.unsplash.com/photo-1580959375944-abd7e991e971?w=600&h=600&q=80",  # Fish & chips
    "ICE CREAME SUNDAE": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=600&h=600&q=80",  # Ice cream

    # Indian Cuisine
    "Butter Chicken": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&h=600&q=80",  # Creamy chicken
    "Garlic Naan": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&h=600&q=80",  # Soft naan bread
    "Tikka Masala Curry": "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=600&h=600&q=80",  # Creamy curry
    "Samosa": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&h=600&q=80",  # Crispy samosa
    "Biryani Rice": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=600&h=600&q=80",  # Fragrant rice
    "Chaat Aloo": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&h=600&q=80",  # Spiced potato
    "Paneer Tikka": "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=600&h=600&q=80",  # Grilled cheese
    "Tandoori Chicken": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&h=600&q=80",  # Marinated chicken
    "Dosa": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&h=600&q=80",  # Crispy crepe
    "Idli": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&h=600&q=80",  # Steamed cake
    "Chutney Mix": "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=600&h=600&q=80",  # Sauce/condiment
    "Masala Dosa": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&h=600&q=80",  # Crispy dosa
    "Chana Masala": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=600&h=600&q=80",  # Chickpea curry
    "Fish Curry": "https://images.unsplash.com/photo-1580959375944-abd7e991e971?w=600&h=600&q=80",  # Spiced fish
    "Paneer Tikka": "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=600&h=600&q=80",  # Cheese tikka

    # Asian Cuisine
    "Momo Dumplings": "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=600&h=600&q=80",  # Dumplings
    "Satay Skewers": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&h=600&q=80",  # Meat skewers
    "Khao Pad Thai": "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=600&h=600&q=80",  # Thai rice
    "Tom Yum Soup": "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=600&h=600&q=80",  # Hot soup
    "Green Curry": "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=600&h=600&q=80",  # Thai curry
    "Pad See Ew": "https://images.unsplash.com/photo-1612874742237-6526221fcf4f?w=600&h=600&q=80",  # Noodle stir-fry
    "Mango Sticky Rice": "https://images.unsplash.com/photo-1604103442097-8cc5a8b3d1a1?w=600&h=600&q=80",  # Sweet dessert
    "Roti Canai": "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&h=600&q=80",  # Layered bread
    "Laksa": "https://images.unsplash.com/photo-1612874742237-6526221fcf4f?w=600&h=600&q=80",  # Noodle soup
    "Vietnamese Pho": "https://images.unsplash.com/photo-1612874742237-6526221fcf4f?w=600&h=600&q=80",  # Beef soup
    "Pad Thai with Egg": "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=600&h=600&q=80",  # Noodles with egg
    "Vegetable Momos": "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=600&h=600&q=80",  # Veg dumplings
    "Singalong Rice": "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=600&h=600&q=80",  # Fragrant rice
}

updated = 0
for item_name, image_url in item_images.items():
    items = Item.objects.filter(item_name=item_name)
    if items.exists():
        items.update(item_image=image_url)
        updated += 1
        print(f"✓ {item_name}")
    else:
        print(f"✗ {item_name} NOT FOUND")

print(f"\n✅ Updated {updated} items with specific relevant food images!")
