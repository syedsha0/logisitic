import hashlib
import json
import os
from database import load_data, save_data

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate_user(email, password):
    """Authenticate user with email and password"""
    users = load_data('users')
    hashed_password = hash_password(password)
    
    for user in users:
        if user['email'] == email and user['password'] == hashed_password:
            return user
    
    return None

def get_user_role(email):
    """Get user role by email"""
    users = load_data('users')
    for user in users:
        if user['email'] == email:
            return user['role']
    return None

def create_user(email, password, name, role, phone, company_name=None):
    """Create a new user"""
    users = load_data('users')
    
    # Check if email already exists
    for user in users:
        if user['email'] == email:
            return False
    
    # Create new user
    new_user = {
        'id': len(users) + 1,
        'email': email,
        'password': hash_password(password),
        'name': name,
        'role': role,
        'phone': phone,
        'company_name': company_name,
        'status': 'active',
        'created_at': str(datetime.now())
    }
    
    users.append(new_user)
    save_data('users', users)
    return True

def get_user_by_email(email):
    """Get user data by email"""
    users = load_data('users')
    for user in users:
        if user['email'] == email:
            return user
    return None