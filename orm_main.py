from sqlalchemy import create_engine, String, delete, ForeignKey, Table, Column, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session, relationship

engine = create_engine('sqlite:///shop.db')

class Base(DeclarativeBase):
    pass

# Many-to-Many Association Table
order_product_association = Table(
    "order_product",
    Base.metadata,
    Column("order_id", ForeignKey("orders.id"), primary_key=True),
    Column("product_id", ForeignKey("products.id"), primary_key=True),
    Column("quantity", Integer, default=1) # Added quantity column
)

class User(Base):
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable = False)
    email: Mapped[str] = mapped_column(String(200), unique = True)

    # Relationship to the Order table
    orders: Mapped[list["Order"]] = relationship(back_populates="user")

class Product(Base):
    __tablename__ = 'products'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable = False)
    price: Mapped[int] = mapped_column(nullable = False)

    # MANY-TO-MANY: Link back to orders
    orders: Mapped[list["Order"]] = relationship(
        secondary=order_product_association,
        back_populates="products"
    )
    
class Order(Base):
    __tablename__ = 'orders'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(50), default="Pending") # New: Pending, Shipped, Delivered, etc.
    
    # Relationship back to the User table
    user: Mapped["User"] = relationship(back_populates="orders")

    # MANY-TO-MANY: Link to products
    products: Mapped[list["Product"]] = relationship(
        secondary=order_product_association,
        back_populates="orders"
    )
    
Base.metadata.create_all(engine)

def clear_db():
    with Session(engine) as session:
        session.execute(delete(order_product_association))
        session.execute(delete(Order))
        session.execute(delete(Product))
        session.execute(delete(User))
        session.commit()
        print("All records have been deleted.")

# --- TEMPLATE FUNCTIONS ---

def add_entry(name, email, product_name, price):
    """Template for adding a new user with an order and product."""
    with Session(engine) as session:
        # 1. Create User
        user = User(name=name, email=email)
        
        # 2. Create Product
        product = Product(name=product_name, price=price)
        
        # 3. Create Order and Link them
        order = Order(user=user)
        order.products.append(product)
        
        session.add_all([user, product])
        session.commit()
        print(f"Added: {name} bought a {product_name}")

def add_user(name, email):
    """Template for adding a user only if they don't exist."""
    with Session(engine) as session:
        existing = session.query(User).filter_by(email=email).first()
        if existing:
            print(f"User {name} already exists. Skipping.")
            return
        user = User(name=name, email=email)
        session.add(user)
        session.commit()
        print(f"Added User: {name}")

def add_product(name, price):
    """Template for adding a product only if it doesn't exist."""
    with Session(engine) as session:
        existing = session.query(Product).filter_by(name=name).first()
        if existing:
            # Optionally update the price if it exists
            existing.price = price
            session.commit()
            print(f"Product {name} already exists. Updated price to ${price}.")
            return
        product = Product(name=name, price=price)
        session.add(product)
        session.commit()
        print(f"Added Product: {name}")

def add_order(email, product_names_with_quantities, status="Pending"):
    """Template for adding an order with specific quantities for each product."""
    with Session(engine) as session:
        user = session.query(User).filter_by(email=email).first()
        if not user:
            print(f"User {email} not found.")
            return
        
        order = Order(user=user, status=status)
        session.add(order)
        session.flush() # Get order.id before inserting into association table

        for p_name, qty in product_names_with_quantities.items():
            product = session.query(Product).filter_by(name=p_name).first()
            if product:
                # Manual insert into association table to include quantity
                session.execute(
                    order_product_association.insert().values(
                        order_id=order.id, 
                        product_id=product.id, 
                        quantity=qty
                    )
                )
            else:
                print(f"Product {p_name} not found.")
        
        session.commit()
        print(f"Added Order for {user.name} with {len(product_names_with_quantities)} types of items.")

def update_order_status(order_id, new_status):
    """Template for updating an order's status by ID."""
    with Session(engine) as session:
        order = session.get(Order, order_id)
        if order:
            old_status = order.status
            order.status = new_status
            session.commit()
            print(f"Updated Order #{order_id} status: {old_status} -> {new_status}")
        else:
            print(f"Order #{order_id} not found.")

def filter_unshipped_orders():
    """Template for querying all orders that are not 'Shipped'."""
    with Session(engine) as session:
        print("\n--- UNSHIPPED ORDERS ---")
        unshipped = session.query(Order).filter(Order.status != "Shipped").all()
        if not unshipped:
            print("No unshipped orders found.")
        for o in unshipped:
            print(f"Order #{o.id} | User: {o.user.name} | Status: {o.status}")
        print("------------------------\n")

def count_user_orders():
    """Template for counting the total number of orders per user."""
    with Session(engine) as session:
        from sqlalchemy import func
        print("\n--- ORDER COUNTS PER USER ---")
        results = session.query(User.name, func.count(Order.id)).join(Order).group_by(User.name).all()
        if not results:
            print("No orders found in database.")
        for name, count in results:
            print(f"User: {name} | Total Orders: {count}")
        print("-----------------------------\n")

def delete_user_by_id(user_id):
    """Template for deleting a specific user and their orders by ID."""
    with Session(engine) as session:
        user = session.get(User, user_id)
        if user:
            # Delete their orders first
            for order in user.orders:
                session.execute(delete(order_product_association).where(order_product_association.c.order_id == order.id))
                session.delete(order)
            session.delete(user)
            session.commit()
            print(f"Deleted user ID: {user_id}")
        else:
            print(f"User with ID {user_id} not found.")

def delete_product_by_name(name):
    """Template for deleting a product by name."""
    with Session(engine) as session:
        product = session.query(Product).filter_by(name=name).first()
        if product:
            # Remove references in association table first
            session.execute(delete(order_product_association).where(order_product_association.c.product_id == product.id))
            session.delete(product)
            session.commit()
            print(f"Deleted product: {name}")

def update_product_price(name, new_price):
    """Template for updating a product's price by its name."""
    with Session(engine) as session:
        product = session.query(Product).filter_by(name=name).first()
        if product:
            old_price = product.price
            product.price = new_price
            session.commit()
            print(f"Updated {name} price: ${old_price} -> ${new_price}")
        else:
            print(f"Product {name} not found.")

def view_all():
    """Template for viewing everything in the database."""
    with Session(engine) as session:
        print("\n--- DATABASE SUMMARY ---")
        users = session.query(User).all()
        products = session.query(Product).all()
        
        print(f"Users ({len(users)}):")
        for u in users:
            print(f"User: {u.name} ({u.email}) | Orders: {len(u.orders)}")
            for o in u.orders:
                # Query the association table to get quantities
                stmt = order_product_association.select().where(order_product_association.c.order_id == o.id)
                assoc_rows = session.execute(stmt).all()
                
                total_price = 0
                items_summary = []
                
                for row in assoc_rows:
                    product = session.get(Product, row.product_id)
                    if product:
                        qty = row.quantity
                        item_total = product.price * qty
                        total_price += item_total
                        items_summary.append(f"{product.name} x{qty} (${product.price} each)")
                
                print(f"    * Order #{o.id}: {', '.join(items_summary)} | Total: ${total_price} | Status: {o.status}")
        
        print(f"\nCatalog ({len(products)} products):")
        for p in products:
            print(f"  - {p.name}: ${p.price}")
        print("------------------------\n")

# --- DB COMMANDS ---

# 1. Clear Database
# clear_db()

# 2. Setup Catalog (3 Products)
# add_product("usb stick", 1200)
# add_product("Monitor", 300)
# add_product("Mouse", 25)

# 3. Setup Users (2 Users)
# add_user("Jerry Mclary", "jerry@example.com")
# add_user("Debbie Downer", "debbie@example.com")

# 4. Setup Orders (4 Orders)
# Format: add_order("email", {"Product": Quantity, "Product": Quantity})
# add_order("jerry@example.com", {"Laptop": 1, "Mouse": 2})    # Order 1
# add_order("jerry@example.com", {"Monitor": 2})               # Order 2
# add_order("debbie@example.com", {"Monitor": 1, "Mouse": 5})     # Order 3
# add_order("debbie@example.com", {"Laptop": 1})                  # Order 4

# 5. Delete specific items (Example)
# delete_user_by_id(1)
# delete_product_by_name("Mouse")

# 6. Update items (Example)
# update_product_price("Laptop", 1100)
# update_order_status(1, "Shipped")

# 7. Queries
# filter_unshipped_orders()
# count_user_orders()

# 8. Review
view_all()





