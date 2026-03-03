import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item
from django.contrib.auth.models import User

u = User.objects.get(id=1)

items_to_add = [
    ("Vietnamese Pho", "Aromatic beef noodle soup with herbs", 10.50),
    ("Pad Thai with Egg", "Stir-fried rice noodles with tamarind", 9.99),
    ("Masala Dosa", "Crispy dosa with spiced potato filling", 8.50),
    ("Butter Chicken", "Tender chicken in creamy tomato sauce", 13.50),
    ("Chana Masala", "Spiced chickpea curry", 9.99),
    ("Fish Curry", "Aromatic fish in coconut curry sauce", 14.99),
    ("Vegetable Momos", "Steamed dumplings with mixed vegetables", 7.99),
]

created_count = 0
for name, desc, price in items_to_add:
    item, is_new = Item.objects.get_or_create(
        user_name=u,
        item_name=name,
        defaults={
            'item_desc': desc,
            'item_price': price,
            'is_available': True,
        }
    )
    if is_new:
        created_count += 1

print(f"✅ Added {created_count} more items! Total now: {Item.objects.count()}")
