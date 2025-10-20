Metanoia Store App: Complete Desktop Store System (Tkinter/SQLite)

This project is a comprehensive desktop application developed using Python and the Tkinter library. It provides a full-featured system for managing a small store, including user authentication, product inventory management, order processing, and visual statistical reporting.

Built with: Python 3.12+, Tkinter, SQLite3, Matplotlib, Pillow (PIL), jdatetime, arabic-reshaper

Key Features (Full-Stack Desktop)

The system is built with two separate panels (User and Admin) and includes the following capabilities:

.General & Core Features

    Local Database: Uses SQLite3 to store user data, products, orders, and the shopping cart.

    Security: Implements authentication and stores hashed passwords (Hashlib).

    Full Persian Language Support: Uses arabic-reshaper and bidi for correct display of Persian characters and text direction in the UI and charts.

    Jalali Calendar Support: Uses jdatetime for accurate logging of order dates and validation of credit card expiration dates using the Persian calendar.

.User Panel & Commerce Management

    Shopping Cart Management: Allows adding/removing products to the cart, saving the cart to the database upon logout, and reloading it upon login.

    Product Display: Products are displayed graphically (with images, using Pillow/PIL) and can be filtered by category.

    Order Processing: Finalizes orders after payment, records them in the orders table, and automatically updates the product inventory (stock).

.Admin Panel & Reporting

    Inventory Management (CRUD): A dedicated panel for adding, updating, and deleting products, including stock levels.

    Visual Reporting: Generates Matplotlib bar charts for sales statistics based on product categories (with Persian labels).

    Order Tracking: View, filter, and track all registered customer orders.

    Code Architecture (Object-Oriented)

The project is structured around a single main class (MetanoiaStoreApp) following Object-Oriented Programming (OOP) principles.
Method	Primary Function
init_db	Initializes the database, creates tables, and inserts default test data.
add_to_cart/remove_from_cart	Cart logic and stock availability validation.
process_payment	Validates card details (including Jalali expiration date) and triggers order finalization.
record_order_and_clear_cart	Logs the order and reduces the stock count in the products table.
show_sales_statistics	Executes the sales query and renders the Matplotlib chart within the Tkinter window.

.Installation and Setup

1. Prerequisites

This project requires Python 3.12 or a compatible version.

2. Install Dependencies

All required libraries are listed in the requirements.txt file.
Bash

# Create a virtual environment (recommended)
python -m venv venv
# Activate the environment (Linux/Mac)
source venv/bin/activate
# Install all required packages
pip install -r requirements.txt

3. Default Login Credentials

You can use these credentials for testing (created in init_db):

    Admin:

        Username: admin

        Password: 13512571

    Regular User:

        Username: ali.ahmadi

        Password: userpass

4. How to Run

Execute the main application file:
Bash

python your_main_file.py  # Replace 'your_main_file.py' with the actual filename

Author

    Maryam Amirkhani

    www.linkedin.com/in/maryam-amirkhani
    
