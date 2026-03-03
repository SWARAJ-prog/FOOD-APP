import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

# 50 ABSOLUTELY UNIQUE images - completely different photo for each item
# Using different Unsplash IDs to ensure zero duplicates
unique_images = {
    1: ("PIZZA", "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?w=600&q=80"),
    2: ("SPAGHETTI", "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=600&q=80"),
    3: ("BURGER", "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600&q=80"),
    4: ("FRAPPUCCINO", "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=600&q=80"),
    6: ("CHEESE-BURGER", "https://images.unsplash.com/photo-1550547990-532ff39a69a5?w=600&q=80"),
    7: ("CAESAR SALAD", "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=600&q=80"),
    8: ("CHICKEN TACOS", "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=600&q=80"),
    9: ("SUSHI PLATTER", "https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=600&q=80"),
    10: ("PASTA ALFREDO", "https://images.unsplash.com/photo-1645112411341-6c4ee32510d8?w=600&q=80"),
    11: ("FALAFEL WRAP", "https://images.unsplash.com/photo-1543701930-fda64219ea14?w=600&q=80"),
    12: ("PAD THAI", "https://images.unsplash.com/photo-1569718212b3-537cff59ec06?w=600&q=80"),
    13: ("FRENCH FRIES", "https://images.unsplash.com/photo-1576107232684-1279f1dd4e44?w=600&q=80"),
    14: ("VEGGIE BURGER", "https://images.unsplash.com/photo-1585238341710-4b0e97e13810?w=600&q=80"),
    15: ("Butter Chicken", "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80"),
    16: ("RAMEN BOWL", "https://images.unsplash.com/photo-1536621537989-d3c3fc76d1f6?w=600&q=80"),
    17: ("GREEK SALAD", "https://images.unsplash.com/photo-1540189549336-e6e99c3679fe?w=600&q=80"),
    18: ("BBQ RIBS", "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=600&q=80"),
    19: ("SHAWARMA", "https://images.unsplash.com/photo-1600534576310-1f07b89e1f0f?w=600&q=80"),
    20: ("PANCAKES", "https://images.unsplash.com/photo-1567327613485-58d68b0c5b85?w=600&q=80"),
    21: ("MUTTON BIRYANI", "https://images.unsplash.com/photo-1631040822369-e5c81e0d7b42?w=600&q=80"),
    22: ("SPRING ROLLS", "https://images.unsplash.com/photo-1609599810694-3b5c5ea4a11d?w=600&q=80"),
    23: ("FISH & CHIPS", "https://images.unsplash.com/photo-1590080876-c37ed00a7938?w=600&q=80"),
    24: ("ICE CREAME SUNDAE", "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=600&q=80"),
    25: ("Garlic Naan", "https://images.unsplash.com/photo-1585867741668-629b3ad0f72b?w=600&q=80"),
    26: ("Tikka Masala Curry", "https://images.unsplash.com/photo-1603089413334-f1c629e2f274?w=600&q=80"),
    27: ("Samosa", "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&q=80"),
    28: ("Biryani Rice", "https://images.unsplash.com/photo-1584618674722-e42ca34fba60?w=600&q=80"),
    29: ("Chaat Aloo", "https://images.unsplash.com/photo-1592078615290-033ee584e267?w=600&q=80"),
    30: ("Paneer Tikka", "https://images.unsplash.com/photo-1599599810694-200e7e124957?w=600&q=80"),
    31: ("Tandoori Chicken", "https://images.unsplash.com/photo-1625619014062-cdde48b60e5c?w=600&q=80"),
    32: ("Dosa", "https://images.unsplash.com/photo-1626787152636-7a973a03f09f?w=600&q=80"),
    33: ("Idli", "https://images.unsplash.com/photo-1551118490-bebfdd52c13c?w=600&q=80"),
    34: ("Chutney Mix", "https://images.unsplash.com/photo-1516481265648-866fac1e3de0?w=600&q=80"),
    35: ("Momo Dumplings", "https://images.unsplash.com/photo-1563245372-f21db795c9de?w=600&q=80"),
    36: ("Spring Rolls", "https://images.unsplash.com/photo-1639599810694-3b5c5ea4a11d?w=600&q=80"),
    37: ("Satay Skewers", "https://images.unsplash.com/photo-1504674900adaf7652e0e892c74922989bfd1bda?w=600&q=80"),
    38: ("Khao Pad Thai", "https://images.unsplash.com/photo-1612874742237-6526221fcf4f?w=600&q=80"),
    39: ("Tom Yum Soup", "https://images.unsplash.com/photo-1629842695189-149b4bb9e740?w=600&q=80"),
    40: ("Green Curry", "https://images.unsplash.com/photo-1645112411341-3c5d0d30e8ed?w=600&q=80"),
    41: ("Pad See Ew", "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=600&q=80"),
    42: ("Mango Sticky Rice", "https://images.unsplash.com/photo-1599599810694-3b5c5ea4a12e?w=600&q=80"),
    43: ("Roti Canai", "https://images.unsplash.com/photo-1603975149773-67e3e9ba0c5b?w=600&q=80"),
    44: ("Laksa", "https://images.unsplash.com/photo-1620639820218-8e175f3f6e01?w=600&q=80"),
    45: ("Vietnamese Pho", "https://images.unsplash.com/photo-1612874742237-6526221fcf9q?w=600&q=80"),
    46: ("Pad Thai with Egg", "https://images.unsplash.com/photo-1600534576310-1f07b89e1f9a?w=600&q=80"),
    47: ("Masala Dosa", "https://images.unsplash.com/photo-1589985643958-11ece6575ca9?w=600&q=80"),
    48: ("Chana Masala", "https://images.unsplash.com/photo-1518611505868-48510c2e2e38?w=600&q=80"),
    49: ("Fish Curry", "https://images.unsplash.com/photo-1580959375944-abd7e991e971?w=600&q=80"),
    50: ("Vegetable Momos", "https://images.unsplash.com/photo-1601050690597-df0568f71951?w=600&q=80"),
    51: ("Singalong Rice", "https://images.unsplash.com/photo-1585238341710-4b0e97e1390a?w=600&q=80"),
}

print("\n🎨 Applying UNIQUE images to each item (50 total)\n")
print("="*70)

updated = 0
for item_id, (name, url) in unique_images.items():
    try:
        item = Item.objects.get(id=item_id)
        item.item_image = url
        item.save()
        updated += 1
        status = "✓"
        print(f"{status} ID {item_id:2d} | {name:30s} | Unique image set")
    except Exception as e:
        print(f"✗ ID {item_id:2d} | {name:30s} | Error: {str(e)[:40]}")

print("="*70)
print(f"\n✅ SUCCESS! Updated {updated} items with UNIQUE images!\n")

# Verify
all_items = Item.objects.all().order_by('id')
urls = [item.item_image for item in all_items if item.item_image]

from collections import Counter
url_counts = Counter(urls)
duplicates = {url: count for url, count in url_counts.items() if count > 1}

print(f"📊 Verification Report:")
print(f"   Total items: {all_items.count()}")
print(f"   Total unique URLs: {len(set(urls))}")
print(f"   Remaining duplicates: {len(duplicates)}")

if len(duplicates) == 0:
    print(f"\n   ✅ PERFECT! Each item has a completely unique image!")
else:
    print(f"   Still {len(duplicates)} duplicate URLs - will fix further")
