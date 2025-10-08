import json
import os
from datetime import datetime

# Data files
DATA_DIR = "data"
FILES = {
    'users': 'users.json',
    'products': 'products.json',
    'orders': 'orders.json',
    'suppliers': 'suppliers.json'
}

def init_database():
    """Initialize database with sample data"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    # Initialize users
    if not os.path.exists(os.path.join(DATA_DIR, FILES['users'])):
        users = [
            {
                'id': 1,
                'email': 'admin@logiflow.com',
                'password': 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f',  # admin123
                'name': 'System Administrator',
                'role': 'admin',
                'phone': '+91 9999999999',
                'company_name': 'LogiFlow Systems',
                'status': 'active',
                'created_at': str(datetime.now())
            },
            {
                'id': 2,
                'email': 'supplier@company.com',
                'password': 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3',  # supplier123
                'name': 'Rajesh Kumar',
                'role': 'supplier',
                'phone': '+91 9876543210',
                'company_name': 'ABC Suppliers Ltd.',
                'status': 'active',
                'created_at': str(datetime.now())
            },
            {
                'id': 3,
                'email': 'customer@email.com',
                'password': '8bb0cf6eb9b17d0f7d22b456f121257dc1254e1f01665370476383ea776df414',  # customer123
                'name': 'Priya Sharma',
                'role': 'customer',
                'phone': '+91 8765432109',
                'company_name': None,
                'status': 'active',
                'created_at': str(datetime.now())
            }
        ]
        save_data('users', users)
    
    # Initialize products
    if not os.path.exists(os.path.join(DATA_DIR, FILES['products'])):
        products = [
            {
                'id': 1,
                'name': 'Premium Basmati Rice',
                'description': 'High-quality aged basmati rice from Punjab',
                'price': 120,
                'category': 'Grains & Cereals',
                'supplier_id': 2,
                'supplier_name': 'ABC Suppliers Ltd.',
                'stock': 500,
                'unit': 'kg',
                'image_url': 'https://images.pexels.com/photos/33239/rice-grain-seed-food.jpg',
                'status': 'active',
                'created_at': str(datetime.now())
            },
            {
                'id': 2,
                'name': 'Organic Wheat Flour',
                'description': 'Stone-ground organic whole wheat flour',
                'price': 85,
                'category': 'Grains & Cereals',
                'supplier_id': 2,
                'supplier_name': 'ABC Suppliers Ltd.',
                'stock': 300,
                'unit': 'kg',
                'image_url': 'https://images.pexels.com/photos/4198018/pexels-photo-4198018.jpeg',
                'status': 'active',
                'created_at': str(datetime.now())
            },
            {
                'id': 3,
                'name': 'Fresh Vegetables Mix',
                'description': 'Seasonal fresh vegetables bundle',
                'price': 150,
                'category': 'Vegetables',
                'supplier_id': 2,
                'supplier_name': 'ABC Suppliers Ltd.',
                'stock': 100,
                'unit': 'bundle',
                'image_url': 'https://images.pexels.com/photos/1300972/pexels-photo-1300972.jpeg',
                'status': 'active',
                'created_at': str(datetime.now())
            }
        ]
        save_data('products', products)
    
    # Initialize orders
    if not os.path.exists(os.path.join(DATA_DIR, FILES['orders'])):
        orders = [
            {
                'id': 1,
                'customer_id': 3,
                'customer_name': 'Priya Sharma',
                'customer_email': 'customer@email.com',
                'items': [
                    {
                        'product_id': 1,
                        'product_name': 'Premium Basmati Rice',
                        'quantity': 10,
                        'price': 120,
                        'supplier_id': 2
                    }
                ],
                'total_amount': 1200,
                'status': 'pending',
                'order_date': str(datetime.now()),
                'delivery_date': None,
                'shipping_address': 'Mumbai, Maharashtra, India',
                'payment_method': 'COD',
                'notes': 'Please deliver between 10 AM - 6 PM'
            }
        ]
        save_data('orders', orders)

def load_data(data_type):
    """Load data from JSON file"""
    file_path = os.path.join(DATA_DIR, FILES[data_type])
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_data(data_type, data):
    """Save data to JSON file"""
    file_path = os.path.join(DATA_DIR, FILES[data_type])
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def get_next_id(data_type):
    """Get next available ID for data type"""
    data = load_data(data_type)
    if not data:
        return 1
    return max([item['id'] for item in data]) + 1