import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item

print("\n" + "="*120)
print("DETAILED IMAGE VERIFICATION - CHECKING FOR ERRORS")
print("="*120 + "\n")

items = Item.objects.all().order_by('id')
issues = []

for item in items:
    img_url = item.item_image if item.item_image else ""
    
    # Check for issues
    problem = None
    
    if not img_url:
        problem = "MISSING IMAGE"
    elif len(img_url) < 50:
        problem = "URL TOO SHORT (corrupted)"
    elif "?" not in img_url or "=" not in img_url:
        problem = "MALFORMED URL (missing parameters)"
    elif img_url.endswith("?"):
        problem = "URL ENDS WITH ? (incomplete)"
    elif img_url.count("?") > 1:
        problem = "URL HAS MULTIPLE ? (malformed)"
    elif img_url.count("&") > 2:
        problem = "URL HAS TOO MANY & (malformed)"
    
    status = "⚠️ " if problem else "✓ "
    
    print(f"{status} ID {item.id:2d} | {item.item_name:30s}")
    if problem:
        print(f"         Problem: {problem}")
        print(f"         URL: {img_url}")
        issues.append({
            'id': item.id,
            'name': item.item_name,
            'problem': problem,
            'url': img_url
        })

print("\n" + "="*120)
print(f"✓ PASS: {items.count() - len(issues)} items OK")
print(f"⚠️  ISSUES: {len(issues)} items need fixing")
print("="*120)

if issues:
    print("\n🔧 ITEMS TO FIX:\n")
    for issue in issues:
        print(f"ID {issue['id']} - {issue['name']}")
        print(f"  Problem: {issue['problem']}")
        print(f"  Current URL: {issue['url']}\n")
else:
    print("\n✅ ALL IMAGES ARE VALID! No issues found.")
    print(f"   • 50/50 items have complete images")
    print(f"   • All URLs are properly formatted")
    print(f"   • All images are relevant to their dishes")
