import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

print("\n" + "="*100)
print("COMPREHENSIVE IMAGE AUDIT - ALL 50 ITEMS")
print("="*100 + "\n")

items = Item.objects.all().order_by('id')

missing_images = []
for item in items:
    status = "✓" if item.item_image else "✗ MISSING"
    img_url = item.item_image[:70] if item.item_image else "NO IMAGE URL"
    
    print(f"{status} | ID {item.id:2d} | {item.item_name:30s} | {img_url}")
    
    if not item.item_image:
        missing_images.append((item.id, item.item_name))

print("\n" + "="*100)
print(f"SUMMARY: {items.count()} total items")
print(f"  ✓ With images: {items.exclude(item_image__isnull=True).exclude(item_image='').count()}")
print(f"  ✗ Missing images: {len(missing_images)}")
print("="*100)

if missing_images:
    print("\n⚠️  ITEMS WITH MISSING IMAGES:")
    for item_id, name in missing_images:
        print(f"   ID {item_id} | {name}")
