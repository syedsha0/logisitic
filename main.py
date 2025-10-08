import streamlit as st
import pandas as pd
from datetime import datetime, date
import hashlib
import json
import os
from auth import authenticate_user, get_user_role, create_user
from admin_dashboard import show_admin_dashboard
from supplier_dashboard import show_supplier_dashboard
from customer_dashboard import show_customer_dashboard
from database import init_database, load_data, save_data
from utils import format_currency, get_order_status_color

# Page configuration
st.set_page_config(
    page_title="LogiFlow - Logistics Management System",
    page_icon="🚛",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1e40af 0%, #3730a3 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: white;
        text-align: center;
        margin: 0;
    }
    .stat-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #3b82f6;
    }
    .success-msg {
        background-color: #d1fae5;
        border: 1px solid #10b981;
        color: #065f46;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .error-msg {
        background-color: #fee2e2;
        border: 1px solid #ef4444;
        color: #991b1b;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f8fafc 0%, #e2e8f0 100%);
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Initialize database
    init_database()
    
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_email' not in st.session_state:
        st.session_state.user_email = None
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None
    if 'user_name' not in st.session_state:
        st.session_state.user_name = None

    # Main header
    st.markdown("""
    <div class="main-header">
        <h1>🚛 LogiFlow - Logistics Management System</h1>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.authenticated:
        show_login_page()
    else:
        show_dashboard()

def show_login_page():
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 🔐 Login to Your Account")
        
        # Login form
        with st.form("login_form"):
            email = st.text_input("📧 Email Address", placeholder="Enter your email")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
            
            col_login, col_register = st.columns(2)
            
            with col_login:
                login_clicked = st.form_submit_button("🚀 Login", use_container_width=True)
            
            with col_register:
                register_clicked = st.form_submit_button("📝 Register", use_container_width=True)
        
        if login_clicked:
            if email and password:
                user_data = authenticate_user(email, password)
                if user_data:
                    st.session_state.authenticated = True
                    st.session_state.user_email = email
                    st.session_state.user_role = user_data['role']
                    st.session_state.user_name = user_data['name']
                    st.success(f"✅ Welcome back, {user_data['name']}!")
                    st.rerun()
                else:
                    st.error("❌ Invalid email or password!")
            else:
                st.error("⚠️ Please fill in all fields!")
        
        if register_clicked:
            st.session_state.show_register = True
            st.rerun()
        
        # Demo credentials info
        st.markdown("---")
        st.markdown("### 🎯 Demo Credentials")
        
        demo_data = {
            "Role": ["👑 Admin", "🏭 Supplier", "🛒 Customer"],
            "Email": ["admin@logiflow.com", "supplier@company.com", "customer@email.com"],
            "Password": ["admin123", "supplier123", "customer123"]
        }
        
        st.table(pd.DataFrame(demo_data))
    
    # Registration form
    if st.session_state.get('show_register', False):
        show_registration_form()

def show_registration_form():
    st.markdown("---")
    st.markdown("### 📝 Create New Account")
    
    with st.form("register_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            reg_name = st.text_input("👤 Full Name", placeholder="Enter your full name")
            reg_email = st.text_input("📧 Email", placeholder="Enter your email")
            reg_phone = st.text_input("📱 Phone", placeholder="Enter your phone number")
        
        with col2:
            reg_password = st.text_input("🔒 Password", type="password", placeholder="Create a password")
            reg_role = st.selectbox("👥 Role", ["customer", "supplier"])
            reg_company = st.text_input("🏢 Company Name", placeholder="Enter company name (optional)")
        
        register_submit = st.form_submit_button("✨ Create Account", use_container_width=True)
        
        if register_submit:
            if reg_name and reg_email and reg_password and reg_phone:
                success = create_user(reg_email, reg_password, reg_name, reg_role, reg_phone, reg_company)
                if success:
                    st.success("🎉 Account created successfully! Please login with your credentials.")
                    st.session_state.show_register = False
                    st.rerun()
                else:
                    st.error("❌ Email already exists!")
            else:
                st.error("⚠️ Please fill in all required fields!")

def show_dashboard():
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👋 Welcome, {st.session_state.user_name}")
        st.markdown(f"**Role:** {st.session_state.user_role.title()}")
        st.markdown(f"**Email:** {st.session_state.user_email}")
        
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user_email = None
            st.session_state.user_role = None
            st.session_state.user_name = None
            st.rerun()
    
    # Show appropriate dashboard based on role
    if st.session_state.user_role == 'admin':
        show_admin_dashboard()
    elif st.session_state.user_role == 'supplier':
        show_supplier_dashboard()
    elif st.session_state.user_role == 'customer':
        show_customer_dashboard()

if __name__ == "__main__":
    main()