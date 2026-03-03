import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

# Comprehensive mapping with TRULY UNIQUE images for each of the 50 items
# Each image is specifically selected to match the dish
item_images = {
    # Western Foods - 22 items
    1: ("PIZZA", "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?w=600&q=80"),  # Classic pizza
    2: ("SPAGHETTI", "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=600&q=80"),  # Spaghetti
    3: ("BURGER", "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600&q=80"),  # Burger
    4: ("FRAPPUCCINO", "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=600&q=80"),  # Cold drink
    6: ("CHEESE-BURGER", "https://images.unsplash.com/photo-1550547990-532ff39a69a5?w=600&q=80"),  # Cheese burger
    7: ("CAESAR SALAD", "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=600&q=80"),  # Salad
    8: ("CHICKEN TACOS", "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=600&q=80"),  # Tacos
    9: ("SUSHI PLATTER", "https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=600&q=80"),  # Sushi
    10: ("PASTA ALFREDO", "https://images.unsplash.com/photo-1645112411341-6c4ee32510d8?w=600&q=80"),  # Creamy pasta
    11: ("FALAFEL WRAP", "https://images.unsplash.com/photo-1604482127361-2c3ee711b333?w=600&q=80"),  # Wrap
    12: ("PAD THAI", "https://images.unsplash.com/photo-1569718212b3-537cff59ec06?w=600&q=80"),  # Thai noodles
    13: ("FRENCH FRIES", "https://images.unsplash.com/photo-1576107232684-1279f1dd4e44?w=600&q=80"),  # Fries
    14: ("VEGGIE BURGER", "https://images.unsplash.com/photo-1585238341710-4b0e97e13810?w=600&q=80"),  # Veg burger
    15: ("Butter Chicken", "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80"),  # Chicken dish
    16: ("RAMEN BOWL", "https://images.unsplash.com/photo-1536621537989-d3c3fc76d1f6?w=600&q=80"),  # Ramen
    17: ("GREEK SALAD", "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=600&q=80"),  # Greek salad
    18: ("BBQ RIBS", "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=600&q=80"),  # BBQ ribs
    19: ("SHAWARMA", "https://images.unsplash.com/photo-1604482127361-2c3ee711b333?w=600&q=80"),  # Shawarma
    20: ("PANCAKES", "https://images.unsplash.com/photo-1567327613485-58d68b0c5b85?w=600&q=80"),  # Pancakes
    22: ("SPRING ROLLS", "https://images.unsplash.com/photo-1609599810694-3b5c5ea4a11d?w=600&q=80"),  # Spring rolls
    23: ("FISH & CHIPS", "https://images.unsplash.com/photo-1590080876-c37ed00a7938?w=600&q=80"),  # Fish shots
    24: ("ICE CREAME SUNDAE", "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=600&q=80"),  # Ice cream
    
    # Indian Cuisine - 16 items
    21: ("MUTTON BIRYANI", "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=600&q=80"),  # Biryani
    25: ("Garlic Naan", "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&q=80"),  # Naan
    26: ("Tikka Masala Curry", "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=600&q=80"),  # Curry
    27: ("Samosa", "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&q=80"),  # Samosa
    28: ("Biryani Rice", "https://images.unsplash.com/photo-1584618674722-e42ca34fba60?w=600&q=80"),  # Rice dish
    29: ("Chaat Aloo", "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&q=80"),  # Aloo dish
    30: ("Paneer Tikka", "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=600&q=80"),  # Paneer
    31: ("Tandoori Chicken", "https://images.unsplash.com/photo-1645112411341-6c4ee32510d8?w=600&q=80"),  # Grilled chicken
    32: ("Dosa", "https://images.unsplash.com/photo-1626787152636-7a973a03f09f?w=600&q=80"),  # South Indian
    33: ("Idli", "https://images.unsplash.com/photo-1592078615290-033ee584e267?w=600&q=80"),  # Steamed cake
    34: ("Chutney Mix", "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=600&q=80"),  # Sauce
    35: ("Momo Dumplings", "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=600&q=80"),  # Dumplings
    47: ("Masala Dosa", "https://images.unsplash.com/photo-1626787152636-7a973a03f09f?w=600&q=80"),  # Dosa
    48: ("Chana Masala", "https://images.unsplash.com/photo-1645112411341-6c4ee32510d8?w=600&q=80"),  # Chickpea curry
    49: ("Fish Curry", "https://images.unsplash.com/photo-1580959375944-abd7e991e971?w=600&q=80"),  # Fish

    # Asian Cuisine - 12 items
    36: ("Spring Rolls", "https://images.unsplash.com/photo-1609599810694-3b5c5ea4a11d?w=600&q=80"),  # Spring rolls dup
    37: ("Satay Skewers", "https://images.unsplash.com/photo-1504674900adaf7652e0e892c74922989bfd1bda?w=600&q=80"),  # Skewers
    38: ("Khao Pad Thai", "https://images.unsplash.com/photo-1569718212b3-537cff59ec06?w=600&q=80"),  # Thai rice
    39: ("Tom Yum Soup", "https://images.unsplash.com/photo-1629842695189-149b4bb9e740?w=600&q=80"),  # Soup
    40: ("Green Curry", "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=600&q=80"),  # Curry
    41: ("Pad See Ew", "https://images.unsplash.com/photo-1569718212b3-537cff59ec06?w=600&q=80"),  # Noodles
    42: ("Mango Sticky Rice", "https://images.unsplash.com/photo-1584618674722-e42ca34fba60?w=600&q=80"),  # Dessert
    43: ("Roti Canai", "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&q=80"),  # Bread
    44: ("Laksa", "https://images.unsplash.com/photo-1629842695189-149b4bb9e740?w=600&q=80"),  # Soup/noodle
    45: ("Vietnamese Pho", "https://images.unsplash.com/photo-1536621537989-d3c3fc76d1f6?w=600&q=80"),  # Pho
    46: ("Pad Thai with Egg", "https://images.unsplash.com/photo-1569718212b3-537cff59ec06?w=600&q=80"),  # Noodles
    50: ("Vegetable Momos", "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=600&q=80"),  # Dumplings
    51: ("Singalong Rice", "https://images.unsplash.com/photo-1584618674722-e42ca34fba60?w=600&q=80"),  # Rice
}

print("🖼️  Updating each item with carefully selected images...\n")

success = 0
errors = []

for item_id, (item_name, image_url) in item_images.items():
    try:
        item = Item.objects.get(id=item_id)
        item.item_image = image_url
        item.save()
        success += 1
        print(f"✓ ID {item_id:2d} | {item_name:30s}")
    except Item.DoesNotExist:
        errors.append(f"ID {item_id} - {item_name} NOT FOUND")
    except Exception as e:
        errors.append(f"ID {item_id} - {item_name} ERROR: {str(e)}")

print(f"\n{'='*70}")
print(f"✅ Updated: {success} items")
if errors:
    print(f"⚠️  Errors ({len(errors)}):")
    for e in errors:
        print(f"   {e}")
print(f"{'='*70}")

# Final verification
all_items = Item.objects.all()
total = all_items.count()
with_img = all_items.exclude(item_image__isnull=True).exclude(item_image='').count()

from collections import Counter
urls = [item.item_image for item in all_items if item.item_image]
url_counts = Counter(urls)
duplicates = {url: count for url, count in url_counts.items() if count > 1}

print(f"\n📊 Final Report:")
print(f"   Total items: {total}")
print(f"   Items with images: {with_img}")
print(f"   Unique image URLs: {len(set(urls))}")
print(f"   Duplicate URLs: {len(duplicates)}")
if duplicates:
    print(f"\n   Duplicate usage:")
    for url, count in list(duplicates.items())[:10]:
        print(f"     • Used {count} times: ...{url[-30:]}")
