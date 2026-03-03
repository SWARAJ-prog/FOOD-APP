#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item
from django.contrib.auth.models import User

def check_and_fix_item_ownership():
    # Get the swaraj user (ID: 1)
    try:
        swaraj_user = User.objects.get(username='swaraj')
        print(f"Found user: {swaraj_user.username} (ID: {swaraj_user.id})")
    except User.DoesNotExist:
        print("User 'swaraj' not found!")
        return

    # Check current item ownership
    items = Item.objects.all()
    print(f"\nTotal items: {items.count()}")

    user_counts = {}
    items_without_user = []

    for item in items:
        if item.user_name:
            username = item.user_name.username
            user_counts[username] = user_counts.get(username, 0) + 1
        else:
            items_without_user.append(item)

    print("\nCurrent item ownership:")
    for username, count in user_counts.items():
        print(f"- {username}: {count} items")

    print(f"\nItems without user: {len(items_without_user)}")

    # Fix ownership - assign all items to swaraj
    updated_count = 0
    for item in items:
        if item.user_name != swaraj_user:
            item.user_name = swaraj_user
            item.save()
            updated_count += 1

    print(f"\n✅ Updated {updated_count} items to be owned by '{swaraj_user.username}'")

    # Final verification
    final_counts = {}
    for item in Item.objects.all():
        username = item.user_name.username if item.user_name else 'None'
        final_counts[username] = final_counts.get(username, 0) + 1

    print("\nFinal item ownership:")
    for username, count in final_counts.items():
        print(f"- {username}: {count} items")

if __name__ == "__main__":
    check_and_fix_item_ownership()