# LogiFlow - Logistics Management System

A comprehensive logistics management system built with Streamlit and Python, featuring role-based authentication and pricing in Indian Rupees (₹).

## Features

### 🔐 Authentication System
- **Admin**: Complete system management
- **Supplier**: Product and order management
- **Customer**: Shopping and order tracking

### 👑 Admin Dashboard
- User management (create, edit, delete users)
- Product management across all suppliers
- Order management and status updates
- Analytics and reporting
- Revenue tracking in ₹

### 🏭 Supplier Dashboard
- Product catalog management
- Inventory tracking
- Order notifications
- Sales analytics
- Stock management

### 🛒 Customer Dashboard
- Product browsing with filters
- Shopping cart functionality
- Order placement and tracking
- Profile management
- Order history

### 💰 Pricing System
- All prices displayed in Indian Rupees (₹)
- Proper currency formatting
- Revenue calculations
- Order totals and summaries

## Installation

1. **Clone or download the project files**

2. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   streamlit run main.py
   ```

4. **Access the application:**
   - Open your browser and go to `http://localhost:8501`

## Demo Credentials

### Admin Access
- **Email:** admin@logiflow.com
- **Password:** admin123

### Supplier Access
- **Email:** supplier@company.com
- **Password:** supplier123

### Customer Access
- **Email:** customer@email.com
- **Password:** customer123

## Project Structure

```
logistics_management/
├── main.py                 # Main Streamlit application
├── auth.py                 # Authentication functions
├── admin_dashboard.py      # Admin interface
├── supplier_dashboard.py   # Supplier interface
├── customer_dashboard.py   # Customer interface
├── database.py            # Data management
├── utils.py               # Utility functions
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── data/                 # Data storage (created automatically)
    ├── users.json
    ├── products.json
    ├── orders.json
    └── suppliers.json
```

## Key Features

### 🎯 Role-Based Access Control
- Secure authentication with password hashing
- Different interfaces for each user role
- Session management

### 📊 Data Management
- JSON-based data storage
- Automatic data initialization
- CRUD operations for all entities

### 💳 Indian Rupee Integration
- Currency formatting: ₹1,200
- Price calculations
- Revenue tracking
- Order totals

### 🛍️ E-commerce Features
- Product catalog with images
- Shopping cart functionality
- Order placement and tracking
- Inventory management

### 📈 Analytics & Reporting
- Sales analytics
- User statistics
- Product performance
- Revenue charts

## Usage

1. **Start the application** using `streamlit run main.py`
2. **Login** with demo credentials or create a new account
3. **Navigate** through different sections based on your role
4. **Manage** products, orders, and users as per your permissions

## Customization

- **Add new product categories** in the category dropdown
- **Modify currency formatting** in `utils.py`
- **Add new user roles** by extending the authentication system
- **Customize the UI** by modifying the Streamlit components

## Data Storage

The system uses JSON files for data storage:
- **users.json**: User accounts and profiles
- **products.json**: Product catalog
- **orders.json**: Order history and status
- **suppliers.json**: Supplier information

## Security Features

- Password hashing using SHA-256
- Session-based authentication
- Role-based access control
- Input validation and sanitization

## Future Enhancements

- Database integration (PostgreSQL/MySQL)
- Email notifications
- Payment gateway integration
- Advanced analytics
- Mobile responsiveness
- API endpoints

---

**Built with ❤️ using Streamlit and Python**

For support or questions, please refer to the documentation or create an issue.