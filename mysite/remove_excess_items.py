#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

def remove_excess_items():
    # Get current count
    current_count = Item.objects.count()
    print(f"Current items: {current_count}")

    if current_count <= 50:
        print("Already have 50 or fewer items. No removal needed.")
        return

    # Remove 10 items to get exactly 50
    items_to_remove = Item.objects.all()[50:]  # Get items after the first 50
    removed_count = 0

    for item in items_to_remove:
        item.delete()
        removed_count += 1

    final_count = Item.objects.count()
    print(f"✅ Removed {removed_count} items. Final count: {final_count}")

if __name__ == "__main__":
    remove_excess_items()