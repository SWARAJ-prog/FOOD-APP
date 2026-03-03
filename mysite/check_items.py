#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
sys.path.append(os.path.dirname(__file__))
django.setup()

from myapp.models import Item
from django.db.models import Count

def check_items():
    print(f"Total items: {Item.objects.count()}")

    print("\nDietary types distribution:")
    dietary_counts = Item.objects.values('dietary_type').annotate(count=Count('dietary_type'))
    for d in dietary_counts:
        print(f"{d['dietary_type']}: {d['count']}")

    print("\nItems without dietary_type:")
    no_dietary = Item.objects.filter(dietary_type__isnull=True)
    print(f"Count: {no_dietary.count()}")
    for item in no_dietary[:10]:
        print(f"- {item.item_name}")

    print("\nFirst 10 items:")
    for item in Item.objects.all()[:10]:
        print(f"- {item.item_name} (dietary: {item.dietary_type}, available: {item.is_available})")

if __name__ == "__main__":
    check_items()