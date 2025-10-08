import streamlit as st
import pandas as pd
from datetime import datetime
from database import load_data, save_data, get_next_id
from utils import format_currency, get_order_status_color
import plotly.express as px
import plotly.graph_objects as go

def show_admin_dashboard():
    st.markdown("## 👑 Admin Dashboard")
    
    # Load data
    users = load_data('users')
    products = load_data('products')
    orders = load_data('orders')
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("### 📊 Admin Menu")
        admin_tab = st.radio(
            "Select Section:",
            ["📈 Overview", "👥 Users", "📦 Products", "🛒 Orders", "📊 Analytics"]
        )
    
    if admin_tab == "📈 Overview":
        show_admin_overview(users, products, orders)
    elif admin_tab == "👥 Users":
        show_users_management(users)
    elif admin_tab == "📦 Products":
        show_products_management(products)
    elif admin_tab == "🛒 Orders":
        show_orders_management(orders)
    elif admin_tab == "📊 Analytics":
        show_analytics(users, products, orders)

def show_admin_overview(users, products, orders):
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="👥 Total Users",
            value=len(users),
            delta=f"+{len([u for u in users if u.get('created_at', '').startswith('2024')])}"
        )
    
    with col2:
        st.metric(
            label="📦 Total Products",
            value=len(products),
            delta=f"+{len([p for p in products if p.get('status') == 'active'])}"
        )
    
    with col3:
        st.metric(
            label="🛒 Total Orders",
            value=len(orders),
            delta=f"+{len([o for o in orders if o.get('status') == 'pending'])}"
        )
    
    with col4:
        total_revenue = sum([order['total_amount'] for order in orders])
        st.metric(
            label="💰 Total Revenue",
            value=format_currency(total_revenue),
            delta="+15.3%"
        )
    
    st.markdown("---")
    
    # Recent orders table
    st.markdown("### 🕒 Recent Orders")
    if orders:
        df_orders = pd.DataFrame(orders)
        df_orders['order_date'] = pd.to_datetime(df_orders['order_date']).dt.strftime('%Y-%m-%d %H:%M')
        df_orders['total_amount'] = df_orders['total_amount'].apply(lambda x: format_currency(x))
        
        st.dataframe(
            df_orders[['id', 'customer_name', 'total_amount', 'status', 'order_date']].head(10),
            use_container_width=True
        )
    else:
        st.info("No orders found.")

def show_users_management(users):
    st.markdown("### 👥 Users Management")
    
    # Add new user section
    with st.expander("➕ Add New User"):
        with st.form("add_user_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                new_name = st.text_input("Full Name")
                new_email = st.text_input("Email")
                new_phone = st.text_input("Phone")
            
            with col2:
                new_role = st.selectbox("Role", ["admin", "supplier", "customer"])
                new_company = st.text_input("Company Name (Optional)")
                new_password = st.text_input("Password", type="password")
            
            if st.form_submit_button("Add User"):
                if new_name and new_email and new_phone and new_password:
                    from auth import hash_password
                    new_user = {
                        'id': get_next_id('users'),
                        'email': new_email,
                        'password': hash_password(new_password),
                        'name': new_name,
                        'role': new_role,
                        'phone': new_phone,
                        'company_name': new_company,
                        'status': 'active',
                        'created_at': str(datetime.now())
                    }
                    users.append(new_user)
                    save_data('users', users)
                    st.success("✅ User added successfully!")
                    st.rerun()
                else:
                    st.error("⚠️ Please fill in all required fields!")
    
    # Users table
    if users:
        df_users = pd.DataFrame(users)
        df_users = df_users[['id', 'name', 'email', 'role', 'phone', 'company_name', 'status']]
        
        st.dataframe(df_users, use_container_width=True)
        
        # User actions
        st.markdown("### ⚙️ User Actions")
        user_to_edit = st.selectbox("Select User to Edit:", [f"{u['name']} ({u['email']})" for u in users])
        
        if user_to_edit:
            selected_user = next(u for u in users if f"{u['name']} ({u['email']})" == user_to_edit)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Toggle Status"):
                    selected_user['status'] = 'inactive' if selected_user['status'] == 'active' else 'active'
                    save_data('users', users)
                    st.success(f"User status updated to {selected_user['status']}")
                    st.rerun()
            
            with col2:
                if st.button("🗑️ Delete User", type="secondary"):
                    users.remove(selected_user)
                    save_data('users', users)
                    st.success("User deleted successfully!")
                    st.rerun()

def show_products_management(products):
    st.markdown("### 📦 Products Management")
    
    # Add new product section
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
                suppliers = load_data('users')
                supplier_options = [f"{s['name']} ({s['company_name']})" 
                                  for s in suppliers if s['role'] == 'supplier']
                prod_supplier = st.selectbox("Supplier", supplier_options)
                prod_stock = st.number_input("Stock Quantity", min_value=0, step=1)
                prod_unit = st.selectbox("Unit", ["kg", "piece", "bundle", "liter", "gram"])
                prod_image = st.text_input("Image URL (Optional)")
            
            if st.form_submit_button("Add Product"):
                if prod_name and prod_desc and prod_price > 0 and prod_supplier:
                    selected_supplier = next(s for s in suppliers 
                                           if f"{s['name']} ({s['company_name']})" == prod_supplier)
                    
                    new_product = {
                        'id': get_next_id('products'),
                        'name': prod_name,
                        'description': prod_desc,
                        'price': prod_price,
                        'category': prod_category,
                        'supplier_id': selected_supplier['id'],
                        'supplier_name': selected_supplier['company_name'],
                        'stock': prod_stock,
                        'unit': prod_unit,
                        'image_url': prod_image,
                        'status': 'active',
                        'created_at': str(datetime.now())
                    }
                    products.append(new_product)
                    save_data('products', products)
                    st.success("✅ Product added successfully!")
                    st.rerun()
                else:
                    st.error("⚠️ Please fill in all required fields!")
    
    # Products table
    if products:
        df_products = pd.DataFrame(products)
        df_products['price_formatted'] = df_products['price'].apply(lambda x: format_currency(x))
        
        display_df = df_products[['id', 'name', 'category', 'price_formatted', 'stock', 'supplier_name', 'status']]
        st.dataframe(display_df, use_container_width=True)

def show_orders_management(orders):
    st.markdown("### 🛒 Orders Management")
    
    if orders:
        # Order status filter
        status_filter = st.selectbox("Filter by Status:", 
            ["All", "pending", "confirmed", "shipped", "delivered", "cancelled"])
        
        filtered_orders = orders if status_filter == "All" else [o for o in orders if o['status'] == status_filter]
        
        # Orders table
        for order in filtered_orders:
            with st.expander(f"Order #{order['id']} - {order['customer_name']} - {format_currency(order['total_amount'])}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Customer:** {order['customer_name']}")
                    st.write(f"**Email:** {order['customer_email']}")
                    st.write(f"**Total:** {format_currency(order['total_amount'])}")
                    st.write(f"**Status:** {order['status'].title()}")
                
                with col2:
                    st.write(f"**Order Date:** {order['order_date'][:10]}")
                    st.write(f"**Payment:** {order.get('payment_method', 'N/A')}")
                    st.write(f"**Address:** {order['shipping_address']}")
                
                # Order items
                st.markdown("**Items:**")
                items_df = pd.DataFrame(order['items'])
                items_df['total'] = items_df['quantity'] * items_df['price']
                items_df['price_formatted'] = items_df['price'].apply(lambda x: format_currency(x))
                items_df['total_formatted'] = items_df['total'].apply(lambda x: format_currency(x))
                
                st.dataframe(items_df[['product_name', 'quantity', 'price_formatted', 'total_formatted']], 
                           use_container_width=True)
                
                # Update order status
                new_status = st.selectbox(f"Update Status for Order #{order['id']}:", 
                    ["pending", "confirmed", "shipped", "delivered", "cancelled"],
                    index=["pending", "confirmed", "shipped", "delivered", "cancelled"].index(order['status']))
                
                if st.button(f"Update Order #{order['id']}", key=f"update_{order['id']}"):
                    order['status'] = new_status
                    if new_status == 'delivered':
                        order['delivery_date'] = str(datetime.now())
                    save_data('orders', orders)
                    st.success(f"Order #{order['id']} status updated to {new_status}!")
                    st.rerun()
    else:
        st.info("No orders found.")

def show_analytics(users, products, orders):
    st.markdown("### 📊 Analytics Dashboard")
    
    if not orders:
        st.info("No data available for analytics.")
        return
    
    # Revenue chart
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 💰 Revenue by Status")
        status_revenue = {}
        for order in orders:
            status = order['status']
            if status not in status_revenue:
                status_revenue[status] = 0
            status_revenue[status] += order['total_amount']
        
        if status_revenue:
            fig_pie = px.pie(
                values=list(status_revenue.values()),
                names=list(status_revenue.keys()),
                title="Revenue Distribution by Order Status"
            )
            st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        st.markdown("#### 📈 Orders by Status")
        status_count = {}
        for order in orders:
            status = order['status']
            status_count[status] = status_count.get(status, 0) + 1
        
        if status_count:
            fig_bar = px.bar(
                x=list(status_count.keys()),
                y=list(status_count.values()),
                title="Number of Orders by Status"
            )
            st.plotly_chart(fig_bar, use_container_width=True)
    
    # User roles distribution
    st.markdown("#### 👥 User Distribution by Role")
    role_count = {}
    for user in users:
        role = user['role']
        role_count[role] = role_count.get(role, 0) + 1
    
    if role_count:
        fig_roles = px.bar(
            x=list(role_count.keys()),
            y=list(role_count.values()),
            title="Users by Role",
            color=list(role_count.keys())
        )
        st.plotly_chart(fig_roles, use_container_width=True)