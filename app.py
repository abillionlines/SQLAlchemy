import streamlit as st
import pandas as pd
from sqlalchemy.orm import Session
from orm_main import engine, Product, User, Order, add_user, add_product, update_order_status, order_product_association

# --- UI COMPONENTS ---

def sidebar_component():
    """Sidebar for data entry."""
    st.sidebar.header("🔧 Admin Actions")
    
    with st.sidebar.expander("👤 Register Customer"):
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        if st.button("Add User"):
            if name and email:
                add_user(name, email)
                st.success(f"User {name} added!")
            else:
                st.error("Please provide both name and email.")

    with st.sidebar.expander("📦 Update Catalog"):
        p_name = st.text_input("Product Name")
        p_price = st.number_input("Price ($)", min_value=0)
        if st.button("Save Product"):
            if p_name:
                add_product(p_name, p_price)
                st.success(f"Product {p_name} saved!")
            else:
                st.error("Please provide a product name.")

def inventory_view():
    """Component to display the product catalog."""
    st.subheader("📦 Product Catalog")
    with Session(engine) as session:
        products = session.query(Product).all()
        if not products:
            st.info("Catalog is empty.")
            return
        
        df = pd.DataFrame([{"ID": p.id, "Name": p.name, "Price": f"${p.price}"} for p in products])
        st.dataframe(df, use_container_width=True, hide_index=True)

def order_management_view():
    """Component for viewing and updating orders."""
    st.subheader("🚚 Order Fulfillment")
    with Session(engine) as session:
        orders = session.query(Order).order_by(Order.id.desc()).all()
        if not orders:
            st.info("No orders found.")
            return

        for o in orders:
            # Card-like container for each order
            with st.container(border=True):
                c1, c2, c3 = st.columns([1, 3, 1])
                with c1:
                    st.write(f"**Order #{o.id}**")
                    st.caption(f"Status: {o.status}")
                
                with c2:
                    # Get items for this order
                    stmt = order_product_association.select().where(order_product_association.c.order_id == o.id)
                    items = session.execute(stmt).all()
                    summary = []
                    for row in items:
                        p = session.get(Product, row.product_id)
                        summary.append(f"{p.name} (x{row.quantity})")
                    st.write(f"**{o.user.name}** ordered:")
                    st.write(", ".join(summary) if summary else "No items")

                with c3:
                    new_status = st.selectbox(
                        "Update State",
                        ["Pending", "Shipped", "Delivered"],
                        index=["Pending", "Shipped", "Delivered"].index(o.status),
                        key=f"status_{o.id}"
                    )
                    if new_status != o.status:
                        update_order_status(o.id, new_status)
                        st.rerun()

# --- MAIN APP LAYOUT ---

def main():
    st.set_page_config(page_title="Store Admin", layout="wide")
    st.title("🛒 Store Management Interface")
    
    # Render Sidebar
    sidebar_component()
    
    # Main Tabs
    tab_orders, tab_inventory = st.tabs(["Active Orders", "Inventory Management"])
    
    with tab_orders:
        order_management_view()
        
    with tab_inventory:
        inventory_view()

if __name__ == "__main__":
    main()
