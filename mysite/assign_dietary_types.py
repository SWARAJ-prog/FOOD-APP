import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

# Assign dietary types based on item names
veg_keywords = ['naan', 'dosa', 'idli', 'chutney', 'samosa', 'chaat', 'aloo', 'paneer', 'masala', 'chana', 'momos', 'vegetable', 'veg', 'pancakes', 'sticky rice', 'mango', 'green curry', 'tom yum', 'laksa', 'pho', 'pad thai', 'pad see ew', 'khao pad thai', 'satay', 'spring rolls', 'momo', 'tikka masala', 'biryani rice', 'singalong rice', 'roti canai']
non_veg_keywords = ['chicken', 'mutton', 'fish', 'tandoori', 'butter chicken', 'tikka', 'satay', 'fish curry', 'fish & chips', 'shwarma', 'bbq ribs', 'tacos', 'falafel wrap', 'shawarma', 'ramen bowl', 'greek salad', 'caesar salad', 'pasta alfredo', 'fettuccine', 'spaghetti', 'frappuccino', 'cheese-burger', 'burger', 'fries', 'sushi platter', 'ramen', 'pho', 'vietnamese pho', 'pad thai with egg', 'khao pad thai', 'satay skewers', 'fish & chips', 'ice cream', 'mutton biryani']

updated = 0
for item in Item.objects.all():
    item_name_lower = item.item_name.lower()

    # Check for non-veg first (more specific)
    if any(keyword in item_name_lower for keyword in non_veg_keywords):
        item.dietary_type = 'non_veg'
        updated += 1
    # Then check for veg
    elif any(keyword in item_name_lower for keyword in veg_keywords):
        item.dietary_type = 'veg'
        updated += 1
    else:
        # Default to veg for ambiguous items
        item.dietary_type = 'veg'
        updated += 1

    item.save()

print(f"✅ Updated dietary types for {updated} items!")

# Show summary
from collections import Counter
types = [item.dietary_type for item in Item.objects.all()]
type_counts = Counter(types)
print("\n📊 Dietary Type Distribution:")
for diet_type, count in type_counts.items():
    print(f"   {diet_type}: {count} items")