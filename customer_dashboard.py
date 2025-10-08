import streamlit as st
import pandas as pd
from datetime import datetime
from database import load_data, save_data, get_next_id
from utils import format_currency
from auth import get_user_by_email

def show_customer_dashboard():
    st.markdown("## 🛒 Customer Dashboard")
    
    # Get current customer data
    customer = get_user_by_email(st.session_state.user_email)
    
    # Load data
    products = load_data('products')
    orders = load_data('orders')
    
    # Filter orders for current customer
    customer_orders = [o for o in orders if o['customer_id'] == customer['id']]
    
    # Initialize cart in session state
    if 'cart' not in st.session_state:
        st.session_state.cart = []
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("### 🛒 Customer Menu")
        customer_tab = st.radio(
            "Select Section:",
            ["🏠 Home", "🛍️ Products", "🛒 Cart", "📋 My Orders", "👤 Profile"]
        )
        
        # Cart summary in sidebar
        if st.session_state.cart:
            st.markdown("---")
            st.markdown("### 🛒 Cart Summary")
            total_items = sum([item['quantity'] for item in st.session_state.cart])
            total_amount = sum([item['quantity'] * item['price'] for item in st.session_state.cart])
            st.write(f"**Items:** {total_items}")
            st.write(f"**Total:** {format_currency(total_amount)}")
    
    if customer_tab == "🏠 Home":
        show_customer_home(customer, customer_orders, products)
    elif customer_tab == "🛍️ Products":
        show_products_catalog(products)
    elif customer_tab == "🛒 Cart":
        show_cart()
    elif customer_tab == "📋 My Orders":
        show_customer_orders(customer_orders)
    elif customer_tab == "👤 Profile":
        show_customer_profile(customer)

def show_customer_home(customer, orders, products):
    st.markdown(f"### Welcome back, {customer['name']}! 👋")
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📋 My Orders",
            value=len(orders),
            delta=f"+{len([o for o in orders if o.get('status') == 'delivered'])}"
        )
    
    with col2:
        total_spent = sum([order['total_amount'] for order in orders])
        st.metric(
            label="💰 Total Spent",
            value=format_currency(total_spent),
            delta="Lifetime"
        )
    
    with col3:
        cart_items = len(st.session_state.cart)
        st.metric(
            label="🛒 Cart Items",
            value=cart_items,
            delta="Current"
        )
    
    with col4:
        available_products = len([p for p in products if p['status'] == 'active' and p['stock'] > 0])
        st.metric(
            label="📦 Available Products",
            value=available_products,
            delta="In Stock"
        )
    
    st.markdown("---")
    
    # Featured products
    st.markdown("### 🌟 Featured Products")
    featured_products = [p for p in products if p['status'] == 'active' and p['stock'] > 0][:6]
    
    if featured_products:
        cols = st.columns(3)
        for idx, product in enumerate(featured_products):
            with cols[idx % 3]:
                with st.container():
                    if product.get('image_url'):
                        st.image(product['image_url'], use_column_width=True)
                    
                    st.markdown(f"**{product['name']}**")
                    st.write(f"{product['description'][:100]}...")
                    st.write(f"**Price:** {format_currency(product['price'])} per {product['unit']}")
                    st.write(f"**Stock:** {product['stock']} {product['unit']}")
                    
                    if st.button(f"Add to Cart", key=f"featured_{product['id']}"):
                        add_to_cart(product)
                        st.success(f"Added {product['name']} to cart!")
                        st.rerun()
    
    # Recent orders
    st.markdown("### 🕒 Recent Orders")
    if orders:
        recent_orders = sorted(orders, key=lambda x: x['order_date'], reverse=True)[:3]
        for order in recent_orders:
            with st.expander(f"Order #{order['id']} - {format_currency(order['total_amount'])} - {order['status'].title()}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Order Date:** {order['order_date'][:10]}")
                    st.write(f"**Status:** {order['status'].title()}")
                    st.write(f"**Items:** {len(order['items'])}")
                
                with col2:
                    st.write(f"**Total:** {format_currency(order['total_amount'])}")
                    st.write(f"**Payment:** {order.get('payment_method', 'N/A')}")
                    if order.get('delivery_date'):
                        st.write(f"**Delivered:** {order['delivery_date'][:10]}")
    else:
        st.info("No orders yet. Start shopping to see your orders here!")

def show_products_catalog(products):
    st.markdown("### 🛍️ Products Catalog")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        categories = list(set([p['category'] for p in products]))
        selected_category = st.selectbox("Category", ["All"] + categories)
    
    with col2:
        price_range = st.slider("Price Range (₹)", 0, 1000, (0, 1000))
    
    with col3:
        search_term = st.text_input("🔍 Search Products", placeholder="Search by name...")
    
    # Filter products
    filtered_products = products
    
    if selected_category != "All":
        filtered_products = [p for p in filtered_products if p['category'] == selected_category]
    
    filtered_products = [p for p in filtered_products 
                        if price_range[0] <= p['price'] <= price_range[1]]
    
    if search_term:
        filtered_products = [p for p in filtered_products 
                           if search_term.lower() in p['name'].lower() or 
                              search_term.lower() in p['description'].lower()]
    
    # Only show active products with stock
    filtered_products = [p for p in filtered_products 
                        if p['status'] == 'active' and p['stock'] > 0]
    
    # Display products
    if filtered_products:
        st.write(f"Found {len(filtered_products)} products")
        
        # Product grid
        cols = st.columns(3)
        for idx, product in enumerate(filtered_products):
            with cols[idx % 3]:
                with st.container():
                    st.markdown("---")
                    
                    if product.get('image_url'):
                        st.image(product['image_url'], use_column_width=True)
                    
                    st.markdown(f"**{product['name']}**")
                    st.write(f"*{product['category']}*")
                    st.write(f"{product['description']}")
                    st.write(f"**Price:** {format_currency(product['price'])} per {product['unit']}")
                    st.write(f"**Supplier:** {product['supplier_name']}")
                    st.write(f"**Stock:** {product['stock']} {product['unit']}")
                    
                    # Quantity selector
                    max_qty = min(10, product['stock'])
                    quantity = st.number_input(
                        "Quantity", 
                        min_value=1, 
                        max_value=max_qty, 
                        value=1, 
                        key=f"qty_{product['id']}"
                    )
                    
                    if st.button(f"🛒 Add to Cart", key=f"add_{product['id']}", use_container_width=True):
                        add_to_cart(product, quantity)
                        st.success(f"Added {quantity} x {product['name']} to cart!")
                        st.rerun()
    else:
        st.info("No products found matching your criteria.")

def add_to_cart(product, quantity=1):
    """Add product to cart"""
    # Check if product already in cart
    for item in st.session_state.cart:
        if item['product_id'] == product['id']:
            item['quantity'] += quantity
            return
    
    # Add new item to cart
    cart_item = {
        'product_id': product['id'],
        'product_name': product['name'],
        'price': product['price'],
        'quantity': quantity,
        'supplier_id': product['supplier_id'],
        'unit': product['unit']
    }
    st.session_state.cart.append(cart_item)

def show_cart():
    st.markdown("### 🛒 Shopping Cart")
    
    if not st.session_state.cart:
        st.info("Your cart is empty. Start shopping to add items!")
        return
    
    # Cart items
    total_amount = 0
    for idx, item in enumerate(st.session_state.cart):
        item_total = item['quantity'] * item['price']
        total_amount += item_total
        
        with st.expander(f"{item['product_name']} - {format_currency(item_total)}"):
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**Product:** {item['product_name']}")
                st.write(f"**Price:** {format_currency(item['price'])} per {item['unit']}")
                st.write(f"**Subtotal:** {format_currency(item_total)}")
            
            with col2:
                new_qty = st.number_input(
                    "Quantity", 
                    min_value=1, 
                    max_value=50, 
                    value=item['quantity'],
                    key=f"cart_qty_{idx}"
                )
                
                if st.button("Update", key=f"update_{idx}"):
                    st.session_state.cart[idx]['quantity'] = new_qty
                    st.rerun()
            
            with col3:
                if st.button("🗑️ Remove", key=f"remove_{idx}"):
                    st.session_state.cart.pop(idx)
                    st.rerun()
    
    # Cart summary
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"### Total: {format_currency(total_amount)}")
        
        if st.button("🗑️ Clear Cart", type="secondary"):
            st.session_state.cart = []
            st.rerun()
    
    with col2:
        if st.button("🚀 Proceed to Checkout", type="primary", use_container_width=True):
            show_checkout(total_amount)

def show_checkout(total_amount):
    st.markdown("### 📋 Checkout")
    
    customer = get_user_by_email(st.session_state.user_email)
    
    with st.form("checkout_form"):
        st.markdown("#### 📍 Delivery Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            delivery_name = st.text_input("Full Name", value=customer['name'])
            delivery_phone = st.text_input("Phone Number", value=customer.get('phone', ''))
            payment_method = st.selectbox("Payment Method", ["COD (Cash on Delivery)", "Online Payment"])
        
        with col2:
            delivery_address = st.text_area("Delivery Address", height=100)
            delivery_notes = st.text_area("Special Instructions (Optional)", height=100)
        
        st.markdown("#### 📋 Order Summary")
        
        # Order items summary
        for item in st.session_state.cart:
            item_total = item['quantity'] * item['price']
            st.write(f"• {item['product_name']} x {item['quantity']} = {format_currency(item_total)}")
        
        st.markdown(f"**Total Amount: {format_currency(total_amount)}**")
        
        if st.form_submit_button("🎉 Place Order", use_container_width=True):
            if delivery_name and delivery_phone and delivery_address:
                # Create order
                orders = load_data('orders')
                new_order = {
                    'id': get_next_id('orders'),
                    'customer_id': customer['id'],
                    'customer_name': delivery_name,
                    'customer_email': customer['email'],
                    'items': st.session_state.cart.copy(),
                    'total_amount': total_amount,
                    'status': 'pending',
                    'order_date': str(datetime.now()),
                    'delivery_date': None,
                    'shipping_address': delivery_address,
                    'payment_method': payment_method,
                    'notes': delivery_notes
                }
                
                orders.append(new_order)
                save_data('orders', orders)
                
                # Clear cart
                st.session_state.cart = []
                
                st.success(f"🎉 Order #{new_order['id']} placed successfully!")
                st.balloons()
                st.rerun()
            else:
                st.error("⚠️ Please fill in all required delivery information!")

def show_customer_orders(orders):
    st.markdown("### 📋 My Orders")
    
    if orders:
        # Sort orders by date (newest first)
        sorted_orders = sorted(orders, key=lambda x: x['order_date'], reverse=True)
        
        for order in sorted_orders:
            status_color = {
                'pending': '🟡',
                'confirmed': '🔵',
                'shipped': '🟠',
                'delivered': '🟢',
                'cancelled': '🔴'
            }.get(order['status'], '⚪')
            
            with st.expander(f"{status_color} Order #{order['id']} - {format_currency(order['total_amount'])} - {order['status'].title()}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Order Date:** {order['order_date'][:10]}")
                    st.write(f"**Status:** {order['status'].title()}")
                    st.write(f"**Payment:** {order.get('payment_method', 'N/A')}")
                    st.write(f"**Total:** {format_currency(order['total_amount'])}")
                
                with col2:
                    st.write(f"**Delivery Address:** {order['shipping_address']}")
                    if order.get('delivery_date'):
                        st.write(f"**Delivered On:** {order['delivery_date'][:10]}")
                    if order.get('notes'):
                        st.write(f"**Notes:** {order['notes']}")
                
                # Order items
                st.markdown("**Items Ordered:**")
                items_df = pd.DataFrame(order['items'])
                items_df['total'] = items_df['quantity'] * items_df['price']
                items_df['price_formatted'] = items_df['price'].apply(lambda x: format_currency(x))
                items_df['total_formatted'] = items_df['total'].apply(lambda x: format_currency(x))
                
                st.dataframe(
                    items_df[['product_name', 'quantity', 'price_formatted', 'total_formatted']], 
                    use_container_width=True
                )
                
                # Order tracking
                progress_map = {
                    'pending': 25,
                    'confirmed': 50,
                    'shipped': 75,
                    'delivered': 100,
                    'cancelled': 0
                }
                
                progress = progress_map.get(order['status'], 0)
                st.progress(progress / 100)
                
                status_text = {
                    'pending': 'Order received and being processed',
                    'confirmed': 'Order confirmed and preparing for shipment',
                    'shipped': 'Order shipped and on the way',
                    'delivered': 'Order delivered successfully',
                    'cancelled': 'Order cancelled'
                }
                
                st.write(f"📍 **Status:** {status_text.get(order['status'], 'Unknown status')}")
    else:
        st.info("No orders found. Start shopping to place your first order!")

def show_customer_profile(customer):
    st.markdown("### 👤 My Profile")
    
    with st.form("profile_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name", value=customer['name'])
            email = st.text_input("Email", value=customer['email'], disabled=True)
            phone = st.text_input("Phone", value=customer.get('phone', ''))
        
        with col2:
            company = st.text_input("Company Name (Optional)", value=customer.get('company_name', ''))
            st.write(f"**Account Status:** {customer.get('status', 'active').title()}")
            st.write(f"**Member Since:** {customer.get('created_at', 'N/A')[:10]}")
        
        if st.form_submit_button("💾 Update Profile"):
            # Update customer data
            users = load_data('users')
            for user in users:
                if user['id'] == customer['id']:
                    user['name'] = name
                    user['phone'] = phone
                    user['company_name'] = company
                    break
            
            save_data('users', users)
            st.success("✅ Profile updated successfully!")
            st.rerun()
    
    st.markdown("---")
    st.markdown("### 🔒 Change Password")
    
    with st.form("password_form"):
        current_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")
        
        if st.form_submit_button("🔄 Change Password"):
            if new_password and new_password == confirm_password:
                from auth import hash_password, authenticate_user
                
                # Verify current password
                if authenticate_user(customer['email'], current_password):
                    # Update password
                    users = load_data('users')
                    for user in users:
                        if user['id'] == customer['id']:
                            user['password'] = hash_password(new_password)
                            break
                    
                    save_data('users', users)
                    st.success("✅ Password changed successfully!")
                else:
                    st.error("❌ Current password is incorrect!")
            else:
                st.error("⚠️ New passwords don't match!")