# Food Delivery & Restaurant Management System

A comprehensive Django-based food delivery and restaurant management web application with REST API, shopping cart, order tracking, user reviews, and restaurant profiles.

![Django](https://img.shields.io/badge/Django-6.0-green)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🚀 Features

### Core Functionality
- **Menu Management** - Browse, search, and filter food items with dietary preferences (Vegetarian, Non-Vegetarian, Vegan)
- **Shopping Cart** - Add/remove items, update quantities, save for later functionality
- **Coupon System** - Apply discount coupons at checkout
- **Order Management** - Place orders, track status, reorder from past orders
- **User Authentication** - Registration, login, logout with Django AllAuth (Email/Password, Google, Facebook)

### Enhanced Features
- **Restaurant Profiles** - Multiple restaurants with menus, ratings, and delivery settings
- **Review & Rating System** - Rate items and restaurants, mark reviews as helpful
- **Delivery Address Management** - Save multiple addresses with map coordinates
- **Favorites/Wishlist** - Save favorite items for quick access
- **Recently Viewed** - Track browsing history
- **Category & Tag System** - Organize items by categories (Popular, Chef's Special, New Arrivals)
- **Order Tracking** - Real-time order status updates

### API Features
- **RESTful API** with Django REST Framework
- **JWT Authentication** - Secure API access with token-based auth
- **API Documentation** - Auto-generated OpenAPI schema with drf-spectacular
- **Filtering & Search** - Advanced filtering, search, and pagination
- **Throttling** - Rate limiting for API endpoints

### Technical Features
- **Custom Middleware** - IP blocking, request logging, timing
- **Soft Deletes** - Items marked as deleted without physical removal
- **Caching** - File-based caching for improved performance
- **Database Indexing** - Optimized queries for better performance

## 📋 Prerequisites

- Python 3.11 or higher
- Django 6.0
- SQLite (development) / PostgreSQL (production)

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd DJANGO\ udemy
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Create a `.env` file in the `mysite` directory:
```env
DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///db.sqlite3
ALLOWED_HOSTS=localhost,127.0.0.1

# Social Authentication (Optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
FACEBOOK_APP_ID=your-facebook-app-id
FACEBOOK_APP_SECRET=your-facebook-app-secret
```

### 5. Run Migrations
```bash
cd mysite
python manage.py migrate
```

### 6. Create Superuser
```bash
python manage.py createsuperuser
```

### 7. Run Development Server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` to view the application.

## 📁 Project Structure

```
DJANGO udemy/
├── mysite/                    # Main Django project
│   ├── mysite/               # Django project settings
│   │   ├── __init__.py
│   │   ├── settings.py       # Project configuration
│   │   ├── urls.py           # URL routing
│   │   ├── wsgi.py           # WSGI config
│   │   └── asgi.py           # ASGI config
│   ├── myapp/                # Main application
│   │   ├── admin.py          # Admin configuration
│   │   ├── apps.py           # App configuration
│   │   ├── forms.py          # Django forms
│   │   ├── managers.py       # Custom model managers
│   │   ├── middleware.py     # Custom middleware
│   │   ├── models.py         # Database models
│   │   ├── permissions.py    # API permissions
│   │   ├── serializers.py    # DRF serializers
│   │   ├── urls.py           # URL patterns
│   │   ├── views.py          # Views & logic
│   │   ├── migrations/       # Database migrations
│   │   ├── static/           # Static files (CSS, JS)
│   │   ├── templates/        # HTML templates
│   │   └── templatetags/     # Custom template tags
│   ├── users/                # User authentication app
│   ├── pictures/             # Media files
│   ├── manage.py             # Django management script
│   └── db.sqlite3            # SQLite database
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## 🔧 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/token/` | Obtain JWT token pair |
| POST | `/api/token/refresh/` | Refresh JWT token |

### Items (CRUD)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/items/` | List all items |
| POST | `/api/items/` | Create new item |
| GET | `/api/items/{id}/` | Get item details |
| PUT | `/api/items/{id}/` | Update item |
| DELETE | `/api/items/{id}/` | Delete item |

### Orders
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/orders/` | List user orders |
| POST | `/api/orders/` | Create new order |
| GET | `/api/orders/{id}/` | Get order details |
| GET | `/api/orders/cart-items/` | Get cart items |

### Cart
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/cart-items/` | Get cart items |

## 🖥️ Web Pages

| URL | Description |
|-----|-------------|
| `/` | Home - Browse all items |
| `/cart/` | Shopping cart |
| `/checkout/` | Checkout page |
| `/orders/` | User's orders |
| `/orders/track/{id}/` | Order tracking |
| `/addresses/` | Delivery addresses |
| `/favorites/` | Favorite items |
| `/restaurants/` | Restaurant list |
| `/restaurant/{slug}/` | Restaurant details |
| `/categories/` | Food categories |
| `/popular/` | Popular items |
| `/specials/` | Chef's specials |
| `/new-arrivals/` | New items |
| `/contact/` | Contact form |
| `/about/` | About us |
| `/accounts/login/` | Login page |
| `/accounts/register/` | Registration page |

## 🗃️ Database Models

### Core Models
- **Item** - Food items with pricing, nutritional info, discounts
- **Category** - Food categories
- **Cart & CartItem** - Shopping cart functionality
- **Order & OrderItem** - Order management
- **Coupon** - Discount codes

### Enhanced Models
- **Review** - Item reviews and ratings
- **DeliveryAddress** - User delivery addresses
- **FoodCategory** - Enhanced categories with icons
- **ItemTag** - Tags (Popular, Special, New, etc.)
- **FavoriteItem** - User favorites
- **RecentlyViewed** - Browse history
- **Cuisine** - Cuisine types
- **RestaurantProfile** - Restaurant information
- **RestaurantTiming** - Operating hours
- **RestaurantReview** - Restaurant reviews
- **RestaurantOffer** - Special offers

## 🔐 Custom Management Commands

```bash
# Create test data
python manage.py shell < create_test_data.py

# Clear cache
python manage.py shell -c "from django.core.cache import cache; cache.clear()"

# Collect static files (production)
python manage.py collectstatic
```

## 🧪 Testing

```bash
# Run tests
python manage.py test

# Check code coverage
coverage run --manage.py test
coverage report
```

## 🔧 Troubleshooting

### Common Issues

1. **Database Migration Errors**
   ```bash
   python manage.py migrate --run-syncdb
   ```

2. **Static Files Not Loading**
   ```bash
   python manage.py collectstatic
   ```

3. **Cache Issues**
   ```bash
   python manage.py shell -c "from django.core.cache import cache; cache.clear()"
   ```

4. **JWT Token Issues**
   - Ensure `SIMPLE_JWT` settings are properly configured
   - Check token expiration settings

## 📝 Configuration Settings

Key settings in `settings.py`:
- `DEBUG` - Debug mode (True/False)
- `ALLOWED_HOSTS` - Allowed hostnames
- `DATABASES` - Database configuration
- `REST_FRAMEWORK` - API settings
- `SIMPLE_JWT` - JWT configuration
- `CACHES` - Cache backend settings

## 📄 License

This project is licensed under the MIT License.

## 👨‍💻 Author

Created as a Django learning project with comprehensive food delivery features.

## 🙏 Acknowledgments

- Django Documentation
- Django REST Framework
- Django AllAuth
- drf-spectacular