def format_currency(amount):
    """Format amount in Indian Rupees"""
    return f"₹{amount:,.0f}"

def get_order_status_color(status):
    """Get color for order status"""
    colors = {
        'pending': '#fbbf24',      # yellow
        'confirmed': '#3b82f6',    # blue
        'shipped': '#f97316',      # orange
        'delivered': '#10b981',    # green
        'cancelled': '#ef4444'     # red
    }
    return colors.get(status, '#6b7280')  # gray default

def format_phone(phone):
    """Format phone number"""
    if phone and len(phone) >= 10:
        return f"+91 {phone[-10:-5]} {phone[-5:]}"
    return phone

def truncate_text(text, max_length=100):
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."

def get_status_emoji(status):
    """Get emoji for status"""
    emojis = {
        'active': '✅',
        'inactive': '❌',
        'pending': '⏳',
        'confirmed': '✅',
        'shipped': '🚚',
        'delivered': '📦',
        'cancelled': '❌'
    }
    return emojis.get(status, '❓')

def calculate_order_total(items):
    """Calculate total amount for order items"""
    return sum(item['quantity'] * item['price'] for item in items)

def get_user_role_emoji(role):
    """Get emoji for user role"""
    emojis = {
        'admin': '👑',
        'supplier': '🏭',
        'customer': '🛒'
    }
    return emojis.get(role, '👤')

def format_date(date_string):
    """Format date string for display"""
    try:
        from datetime import datetime
        date_obj = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return date_obj.strftime('%d %b %Y, %I:%M %p')
    except:
        return date_string[:10] if date_string else 'N/A'

def get_category_emoji(category):
    """Get emoji for product category"""
    emojis = {
        'Grains & Cereals': '🌾',
        'Vegetables': '🥬',
        'Fruits': '🍎',
        'Dairy': '🥛',
        'Spices': '🌶️',
        'Other': '📦'
    }
    return emojis.get(category, '📦')