import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item
from django.contrib.auth.models import User

u = User.objects.get(id=1)

items_to_add = [
    ("Garlic Naan", "Soft naan bread with garlic and butter", 3.50),
    ("Tikka Masala Curry", "Creamy tomato-based curry with spices", 12.99),
    ("Samosa", "Crispy pastry with potato and pea filling", 4.50),
    ("Biryani Rice", "Fragrant basmati rice with spices and meat", 14.99),
    ("Chaat Aloo", "Spiced potato snack with tamarind", 5.99),
    ("Paneer Tikka", "Grilled cottage cheese cubes with sauce", 11.99),
    ("Tandoori Chicken", "Marinated and grilled chicken", 13.99),
    ("Dosa", "Crispy fermented rice and lentil crepe", 8.99),
    ("Idli", "Steamed rice and lentil cakes", 6.99),
    ("Chutney Mix", "Assorted chutneys with spices", 4.99),
    ("Momo Dumplings", "Steamed or fried pockets of filling", 9.99),
    ("Spring Rolls", "Crispy rolls with vegetable filling", 5.50),
    ("Satay Skewers", "Grilled meat on sticks with peanut sauce", 10.99),
    ("Khao Pad Thai", "Stir-fried rice with vegetables", 9.50),
    ("Tom Yum Soup", "Spicy soup with coconut and lime", 7.99),
    ("Green Curry", "Aromatic green curry with vegetables", 11.50),
    ("Pad See Ew", "Stir-fried noodles with soy sauce", 9.99),
    ("Mango Sticky Rice", "Sweet dessert with mango and coconut", 6.50),
    ("Roti Canai", "Layered flatbread with condensed milk", 5.99),
    ("Laksa", "Spicy noodle soup with coconut cream", 10.99),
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

print(f"✅ Added {created_count} items! Total now: {Item.objects.count()}")
