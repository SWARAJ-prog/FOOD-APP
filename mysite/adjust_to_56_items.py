#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

def adjust_to_56_items():
    current_count = Item.objects.count()
    print(f"Current items: {current_count}")

    if current_count == 56:
        print("Already have exactly 56 items.")
        return

    if current_count > 56:
        # Remove excess items
        items_to_remove = Item.objects.all()[56:]  # Get items after the first 56
        removed_count = 0

        for item in items_to_remove:
            item.delete()
            removed_count += 1

        final_count = Item.objects.count()
        print(f"✅ Removed {removed_count} items. Final count: {final_count}")

    elif current_count < 56:
        # Add more items if needed
        items_needed = 56 - current_count
        print(f"Need to add {items_needed} more items. Current count is {current_count}, target is 56.")

if __name__ == "__main__":
    adjust_to_56_items()