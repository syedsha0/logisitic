import streamlit as st
import pandas as pd
from datetime import datetime
from database import load_data, save_data, get_next_id
from utils import format_currency
from auth import get_user_by_email

def show_supplier_dashboard():
    st.markdown("## 🏭 Supplier Dashboard")
    
    # Get current supplier data
    supplier = get_user_by_email(st.session_state.user_email)
    
    # Load data
    products = load_data('products')
    orders = load_data('orders')
    
    # Filter data for current supplier
    supplier_products = [p for p in products if p['supplier_id'] == supplier['id']]
    supplier_orders = []
    for order in orders:
        supplier_items = [item for item in order['items'] if item['supplier_id'] == supplier['id']]
        if supplier_items:
            supplier_order = order.copy()
            supplier_order['items'] = supplier_items
            supplier_order['total_amount'] = sum(item['quantity'] * item['price'] for item in supplier_items)
            supplier_orders.append(supplier_order)
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("### 🏭 Supplier Menu")
        supplier_tab = st.radio(
            "Select Section:",
            ["📈 Overview", "📦 My Products", "🛒 Orders", "📊 Analytics"]
        )
    
    if supplier_tab == "📈 Overview":
        show_supplier_overview(supplier, supplier_products, supplier_orders)
    elif supplier_tab == "📦 My Products":
        show_supplier_products(supplier, supplier_products)
    elif supplier_tab == "🛒 Orders":
        show_supplier_orders(supplier_orders)
    elif supplier_tab == "📊 Analytics":
        show_supplier_analytics(supplier_products, supplier_orders)

def show_supplier_overview(supplier, products, orders):
    st.markdown(f"### Welcome, {supplier['name']} 👋")
    st.markdown(f"**Company:** {supplier.get('company_name', 'N/A')}")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📦 My Products",
            value=len(products),
            delta=f"+{len([p for p in products if p.get('status') == 'active'])}"
        )
    
    with col2:
        st.metric(
            label="🛒 Orders Received",
            value=len(orders),
            delta=f"+{len([o for o in orders if o.get('status') == 'pending'])}"
        )
    
    with col3:
        total_stock = sum([p['stock'] for p in products])
        st.metric(
            label="📊 Total Stock",
            value=total_stock,
            delta="Units"
        )
    
    with col4:
        total_revenue = sum([order['total_amount'] for order in orders])
        st.metric(
            label="💰 Revenue",
            value=format_currency(total_revenue),
            delta="+12.5%"
        )
    
    st.markdown("---")
    
    # Recent orders
    st.markdown("### 🕒 Recent Orders")
    if orders:
        for order in orders[:5]:
            with st.expander(f"Order #{order['id']} - {order['customer_name']} - {format_currency(order['total_amount'])}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Customer:** {order['customer_name']}")
                    st.write(f"**Status:** {order['status'].title()}")
                    st.write(f"**Order Date:** {order['order_date'][:10]}")
                
                with col2:
                    st.write(f"**Total Amount:** {format_currency(order['total_amount'])}")
                    st.write(f"**Items:** {len(order['items'])}")
                    st.write(f"**Address:** {order['shipping_address']}")
                
                # Items table
                items_df = pd.DataFrame(order['items'])
                items_df['total'] = items_df['quantity'] * items_df['price']
                items_df['price_formatted'] = items_df['price'].apply(lambda x: format_currency(x))
                items_df['total_formatted'] = items_df['total'].apply(lambda x: format_currency(x))
                
                st.dataframe(items_df[['product_name', 'quantity', 'price_formatted', 'total_formatted']], 
                           use_container_width=True)
    else:
        st.info("No orders received yet.")

def show_supplier_products(supplier, products):
    st.markdown("### 📦 My Products")
    
    # Add new product
    with st.expander("➕ Add New Product"):
        with st.form("add_product_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                prod_name = st.text_input("Product Name")
                prod_desc = st.text_area("Description")
                prod_price = st.number_input("Price (₹)", min_value=0.0, step=1.0)
                prod_category = st.selectbox("Category", 
                    ["Grains & Cereals", "Vegetables", "Fruits", "Dairy", "Spices", "Other"])
            
            with col2:
                prod_stock = st.number_input("Stock Quantity", min_value=0, step=1)
                prod_unit = st.selectbox("Unit", ["kg", "piece", "bundle", "liter", "gram"])
                prod_image = st.text_input("Image URL (Optional)")
            
            if st.form_submit_button("Add Product"):
                if prod_name and prod_desc and prod_price > 0:
                    all_products = load_data('products')
                    new_product = {
                        'id': get_next_id('products'),
                        'name': prod_name,
                        'description': prod_desc,
                        'price': prod_price,
                        'category': prod_category,
                        'supplier_id': supplier['id'],
                        'supplier_name': supplier.get('company_name', supplier['name']),
                        'stock': prod_stock,
                        'unit': prod_unit,
                        'image_url': prod_image,
                        'status': 'active',
                        'created_at': str(datetime.now())
                    }
                    all_products.append(new_product)
                    save_data('products', all_products)
                    st.success("✅ Product added successfully!")
                    st.rerun()
                else:
                    st.error("⚠️ Please fill in all required fields!")
    
    # Products list
    if products:
        for product in products:
            with st.expander(f"{product['name']} - {format_currency(product['price'])} per {product['unit']}"):
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.write(f"**Description:** {product['description']}")
                    st.write(f"**Category:** {product['category']}")
                    st.write(f"**Stock:** {product['stock']} {product['unit']}")
                    st.write(f"**Status:** {product['status'].title()}")
                
                with col2:
                    if product.get('image_url'):
                        st.image(product['image_url'], width=150)
                
                with col3:
                    # Update stock
                    new_stock = st.number_input(f"Update Stock", 
                                              value=product['stock'], 
                                              min_value=0, 
                                              key=f"stock_{product['id']}")
                    
                    if st.button(f"Update Stock", key=f"update_stock_{product['id']}"):
                        all_products = load_data('products')
                        for p in all_products:
                            if p['id'] == product['id']:
                                p['stock'] = new_stock
                                break
                        save_data('products', all_products)
                        st.success("Stock updated!")
                        st.rerun()
                    
                    # Toggle status
                    if st.button(f"Toggle Status", key=f"toggle_{product['id']}"):
                        all_products = load_data('products')
                        for p in all_products:
                            if p['id'] == product['id']:
                                p['status'] = 'inactive' if p['status'] == 'active' else 'active'
                                break
                        save_data('products', all_products)
                        st.success("Status updated!")
                        st.rerun()
    else:
        st.info("No products added yet. Add your first product above!")

def show_supplier_orders(orders):
    st.markdown("### 🛒 Orders for My Products")
    
    if orders:
        # Status filter
        status_filter = st.selectbox("Filter by Status:", 
            ["All", "pending", "confirmed", "shipped", "delivered", "cancelled"])
        
        filtered_orders = orders if status_filter == "All" else [o for o in orders if o['status'] == status_filter]
        
        # Orders display
        for order in filtered_orders:
            with st.expander(f"Order #{order['id']} - {order['customer_name']} - {format_currency(order['total_amount'])}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Customer:** {order['customer_name']}")
                    st.write(f"**Email:** {order['customer_email']}")
                    st.write(f"**Phone:** Contact via admin")
                    st.write(f"**Status:** {order['status'].title()}")
                
                with col2:
                    st.write(f"**Order Date:** {order['order_date'][:10]}")
                    st.write(f"**Total Amount:** {format_currency(order['total_amount'])}")
                    st.write(f"**Payment:** {order.get('payment_method', 'N/A')}")
                    st.write(f"**Address:** {order['shipping_address']}")
                
                # Items for this supplier
                st.markdown("**Your Items in this Order:**")
                items_df = pd.DataFrame(order['items'])
                items_df['total'] = items_df['quantity'] * items_df['price']
                items_df['price_formatted'] = items_df['price'].apply(lambda x: format_currency(x))
                items_df['total_formatted'] = items_df['total'].apply(lambda x: format_currency(x))
                
                st.dataframe(items_df[['product_name', 'quantity', 'price_formatted', 'total_formatted']], 
                           use_container_width=True)
                
                # Notes
                if order.get('notes'):
                    st.write(f"**Customer Notes:** {order['notes']}")
    else:
        st.info("No orders received yet.")

def show_supplier_analytics(products, orders):
    st.markdown("### 📊 My Analytics")
    
    if not products and not orders:
        st.info("No data available for analytics.")
        return
    
    # Product performance
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📦 Products by Category")
        if products:
            category_count = {}
            for product in products:
                cat = product['category']
                category_count[cat] = category_count.get(cat, 0) + 1
            
            import plotly.express as px
            fig_cat = px.pie(
                values=list(category_count.values()),
                names=list(category_count.keys()),
                title="Product Distribution by Category"
            )
            st.plotly_chart(fig_cat, use_container_width=True)
    
    with col2:
        st.markdown("#### 💰 Revenue by Product")
        if orders:
            product_revenue = {}
            for order in orders:
                for item in order['items']:
                    prod_name = item['product_name']
                    revenue = item['quantity'] * item['price']
                    product_revenue[prod_name] = product_revenue.get(prod_name, 0) + revenue
            
            if product_revenue:
                import plotly.express as px
                fig_rev = px.bar(
                    x=list(product_revenue.keys()),
                    y=list(product_revenue.values()),
                    title="Revenue by Product"
                )
                st.plotly_chart(fig_rev, use_container_width=True)
    
    # Stock levels
    st.markdown("#### 📊 Current Stock Levels")
    if products:
        stock_df = pd.DataFrame(products)
        stock_df['price_formatted'] = stock_df['price'].apply(lambda x: format_currency(x))
        
        st.dataframe(
            stock_df[['name', 'category', 'stock', 'unit', 'price_formatted', 'status']],
            use_container_width=True
        )
        
        # Low stock alert
        low_stock = [p for p in products if p['stock'] < 50]
        if low_stock:
            st.warning(f"⚠️ {len(low_stock)} products have low stock (< 50 units)")
            for product in low_stock:
                st.write(f"• {product['name']}: {product['stock']} {product['unit']} remaining")