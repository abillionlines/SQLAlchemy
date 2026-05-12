# 🛒 Store Management System

A simple, Python-powered inventory and order management system built with **Streamlit** and **SQLAlchemy**. This application allows administrators to manage a product catalog, register customers, and track order fulfillment using a local SQLite database.

## 🚀 Features

- **Inventory Management**: View, add, and update products in your catalog.
- **Customer Registration**: Register new users with their name and email.
- **Order Tracking**: Monitor active orders and update their status (Pending, Shipped, Delivered).
- **Persistent Storage**: Data is stored locally in a `shop.db` SQLite database using SQLAlchemy ORM.

## 🛠️ Tech Stack

- **Frontend**: [Streamlit](https://streamlit.io/)
- **Database ORM**: [SQLAlchemy](https://www.sqlalchemy.org/)
- **Database**: SQLite (local)
- **Language**: Python 3.x

## 🏁 Getting Started

### 1. Prerequisite

Ensure you have Python 3.x installed on your system.

### 2. Setup Environment

It is recommended to use a virtual environment to keep dependencies organized.

```bash
# Create a virtual environment
python -m venv venv

# Activate it (macOS/Linux)
source venv/bin/activate

# Activate it (Windows)
# venv\Scripts\activate
```

### 3. Install Dependencies

Install the required packages using pip:

```bash
pip install streamlit sqlalchemy pandas mysql-connector-python
```

### 4. Run the Application

To launch the Streamlit interface:

```bash
streamlit run app.py
```

## 📂 Project Structure

- `app.py`: The main Streamlit application containing the UI logic and layout.
- `orm_main.py`: Database models (User, Product, Order) and SQLAlchemy configuration.
- `shop.db`: The SQLite database file (generated automatically on first run).

## 🔧 Database Schema

The system uses a relational schema with the following entities:

- **Users**: Stores customer information.
- **Products**: Stores items available in the catalog.
- **Orders**: Links users to their purchases.
- **Order_Product**: A many-to-many association table that tracks which products are in which orders, including quantities.
