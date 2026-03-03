import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item
from django.contrib.auth.models import User

u = User.objects.get(id=1)

Item.objects.get_or_create(
    user_name=u,
    item_name="Singalong Rice",
    defaults={
        'item_desc': "Coconut-infused fragrant rice",
        'item_price': 8.99,
        'is_available': True,
    }
)

print(f"✅ Total items now: {Item.objects.count()}")
