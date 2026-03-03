import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.models import Item
from django.contrib.auth.models import User

# Get the default user
user = User.objects.get(id=1)

# Food items data: (name, description, price, image_url)
food_items = [
    ("Margherita Pizza", "Classic Italian pizza with fresh tomatoes, mozzarella, and basil", 450, "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?w=500"),
    ("Butter Chicken Tikka", "Tender chicken in creamy tomato-butter sauce with aromatic spices", 520, "https://images.unsplash.com/photo-1603894542802-f6741f70a126?w=500"),
    ("Hyderabadi Biryani", "Fragrant basmati rice with marinated lamb and special spices", 480, "https://images.unsplash.com/photo-1612874742237-6526221fcf4d?w=500"),
    ("Caesar Salad", "Fresh romaine lettuce with parmesan, croutons, and creamy caesar dressing", 380, "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=500"),
    ("Fish & Chips", "Crispy battered fish fillet with golden fried potatoes and tartar sauce", 550, "https://images.unsplash.com/photo-1612874742237-6526221fcf4d?w=500"),
    ("Tandoori Chicken", "Succulent chicken marinated in yogurt and tandoori spices", 480, "https://images.unsplash.com/photo-1599599810694-b5ac4dd64b73?w=500"),
    ("Spaghetti Carbonara", "Creamy pasta with bacon, eggs, and authentic Italian seasoning", 420, "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=500"),
    ("Paneer Tikka Masala", "Cottage cheese cubes in aromatic tomato-cream sauce", 450, "https://images.unsplash.com/photo-1570915775835-a90b50e55b11?w=500"),
    ("Korean Beef Bulgogi", "Marinated tender beef with sweet and savory Asian flavors", 520, "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=500"),
    ("Pad Thai", "Stir-fried rice noodles with shrimp, tofu, and peanut sauce", 490, "https://images.unsplash.com/photo-1585238341710-4abb9fd3a48b?w=500"),
    ("Falafel Wrap", "Crispy chickpea patties with hummus and fresh vegetables", 380, "https://images.unsplash.com/photo-1579631821162-7a5450d904e5?w=500"),
    ("Spring Rolls", "Crispy rice paper rolls filled with vegetables and shrimp", 320, "https://images.unsplash.com/photo-1609501676725-7186f017a4b7?w=500"),
    ("Chicken Shawarma", "Spiced chicken with tahini sauce wrapped in pita bread", 420, "https://images.unsplash.com/photo-1599599810694-b5ac4dd64b73?w=500"),
    ("Chicken Momos", "Steamed dumplings filled with spiced chicken and vegetables", 380, "https://images.unsplash.com/photo-1563245372-f21db0247dd9?w=500"),
    ("Tonkotsu Ramen", "Rich pork broth with noodles, soft egg, and BBQ pork", 550, "https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=500"),
    ("Chicken Caesar Pizza", "Pizza topped with grilled chicken, parmesan, and caesar sauce", 480, "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?w=500"),
    ("Dal Makhani", "Creamy lentil curry with butter and cream, slow-cooked", 420, "https://images.unsplash.com/photo-1612874742237-6526221fcf4d?w=500"),
    ("Grilled Salmon Steak", "Fresh salmon fillet grilled with lemon and herbs", 650, "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=500"),
    ("Vegetable Fried Rice", "Fluffy rice with mixed vegetables, soy sauce, and sesame oil", 380, "https://images.unsplash.com/photo-1585238341710-4abb9fd3a48b?w=500"),
    ("Thai Green Curry", "Spicy green curry with coconut milk and fresh basil", 490, "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=500"),
    ("Chole Bhature", "Fluffy fried bread served with spiced chickpea curry", 320, "https://images.unsplash.com/photo-1596040033411-c06bebf7b6e5?w=500"),
    ("BBQ Chicken Ribs", "Tender ribs glazed with smoky barbecue sauce", 580, "https://images.unsplash.com/photo-1555939594-58d7cb561404?w=500"),
    ("Greek Feta Salad", "Tomatoes, cucumbers, olives, and feta cheese with olive oil", 400, "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=500"),
    ("Shrimp Scampi Pasta", "Garlic butter shrimp with white wine sauce over pasta", 540, "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=500"),
    ("Mushroom Risotto", "Creamy arborio rice with wild mushrooms and parmesan", 450, "https://images.unsplash.com/photo-1476124369162-f4978d5cfc23?w=500"),
    ("Chicken Schnitzel", "Breaded and fried thin chicken cutlet with lemon sauce", 480, "https://images.unsplash.com/photo-1598103442097-8b74394b95c6?w=500"),
    ("Quinoa Buddha Bowl", "Nutritious bowl with quinoa, roasted vegetables, and tahini", 420, "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=500"),
    ("Lamb Seekh Kebab", "Minced lamb kebabs with aromatic spices, grilled to perfection", 550, "https://images.unsplash.com/photo-1596040033411-c06bebf7b6e5?w=500"),
    ("Tomato Basil Soup", "Creamy tomato soup with fresh basil and croutons", 320, "https://images.unsplash.com/photo-1547592166-23ac45744acd?w=500"),
    ("Prawn Biryani", "Fragrant biryani with large prawns and basmati rice", 520, "https://images.unsplash.com/photo-1612874742237-6526221fcf4d?w=500"),
]

# Add items
for name, desc, price, image in food_items:
    Item.objects.create(
        user_name=user,
        item_name=name,
        item_desc=desc,
        item_price=price,
        item_image=image,
        is_available=True
    )

print(f"✅ Successfully added {len(food_items)} new food items!")
print(f"📊 Total items in database: {Item.objects.count()}")
