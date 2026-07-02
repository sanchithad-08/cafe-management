"""
Cafe Management System
-----------------------
A Streamlit application to manage a cafe's menu, take orders/billing,
track inventory, and analyze sales through interactive visualizations.

Run with:
    streamlit run cafe_management.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os
from datetime import datetime

# ----------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Cafe Management System",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------
# CUSTOM CSS STYLING
# ----------------------------------------------------------------------
st.markdown(
    """
    <style>
    .main {
        background-color: #FAF6F1;
    }
    .title-box {
        background: linear-gradient(90deg, #6F4E37, #A9746E);
        padding: 25px;
        border-radius: 12px;
        margin-bottom: 20px;
    }
    .title-box h1 {
        color: #FFF8F0;
        font-family: 'Trebuchet MS', sans-serif;
        margin-bottom: 5px;
    }
    .title-box p {
        color: #F3E5DC;
        font-size: 16px;
        margin: 0;
    }
    .metric-card {
        background-color: #FFFFFF;
        border-left: 6px solid #6F4E37;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 1px 1px 6px rgba(0,0,0,0.08);
        margin-bottom: 10px;
    }
    .stButton>button {
        background-color: #6F4E37;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 8px 18px;
    }
    .stButton>button:hover {
        background-color: #543A28;
        color: #FFF8F0;
    }
    section[data-testid="stSidebar"] {
        background-color: #EFE3D8;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------
# CONSTANTS / FILE PATHS
# ----------------------------------------------------------------------
MENU_FILE = "menu.csv"
ORDERS_FILE = "orders.csv"

ORDER_COLUMNS = [
    "Order_ID", "Date", "Time", "Item_Name", "Category",
    "Quantity", "Price", "Total", "Payment_Mode",
]

# ----------------------------------------------------------------------
# DATA LOADING HELPERS
# ----------------------------------------------------------------------
@st.cache_data
def load_menu():
    if os.path.exists(MENU_FILE):
        return pd.read_csv(MENU_FILE)
    # fallback minimal menu if file missing
    return pd.DataFrame([
        {"Item_ID": 1, "Item_Name": "Espresso", "Category": "Beverages", "Price": 90, "Stock": 50},
        {"Item_ID": 2, "Item_Name": "Veg Sandwich", "Category": "Snacks", "Price": 100, "Stock": 30},
    ])


def load_orders():
    if os.path.exists(ORDERS_FILE):
        return pd.read_csv(ORDERS_FILE)
    return pd.DataFrame(columns=ORDER_COLUMNS)


def save_order_rows(rows_df):
    orders = load_orders()
    updated = pd.concat([orders, rows_df], ignore_index=True)
    updated.to_csv(ORDERS_FILE, index=False)


# ----------------------------------------------------------------------
# SESSION STATE INIT
# ----------------------------------------------------------------------
if "cart" not in st.session_state:
    st.session_state.cart = []  # list of dicts: item, category, qty, price

menu_df = load_menu()

# ----------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------
st.markdown(
    """
    <div class="title-box">
        <h1>☕ Cafe Management System</h1>
        <p>Manage your menu, bill customers, track inventory, and explore sales
        insights — all from one dashboard.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------------------------------------------
st.sidebar.title("🧭 Navigation")
page = st.sidebar.radio(
    "Go to",
    ["🧾 Place Order", "📋 Menu Management", "📦 Inventory", "📊 Sales Dashboard"],
)

# ========================================================================
# PAGE 1: PLACE ORDER (BILLING)
# ========================================================================
if page == "🧾 Place Order":
    st.subheader("Place a New Order")

    col1, col2 = st.columns([2, 1])

    with col1:
        category_filter = st.selectbox(
            "Filter by category", ["All"] + sorted(menu_df["Category"].unique().tolist())
        )
        shown_menu = menu_df if category_filter == "All" else menu_df[menu_df["Category"] == category_filter]

        item_choice = st.selectbox("Select item", shown_menu["Item_Name"].tolist())
        item_row = menu_df[menu_df["Item_Name"] == item_choice].iloc[0]
        qty = st.number_input("Quantity", min_value=1, max_value=int(item_row["Stock"]), value=1)

        st.write(f"**Price:** ₹{item_row['Price']}  |  **Available Stock:** {item_row['Stock']}")

        if st.button("➕ Add to Cart"):
            st.session_state.cart.append(
                {
                    "Item_Name": item_row["Item_Name"],
                    "Category": item_row["Category"],
                    "Quantity": qty,
                    "Price": item_row["Price"],
                    "Total": qty * item_row["Price"],
                }
            )
            st.success(f"Added {qty} x {item_row['Item_Name']} to cart.")

    with col2:
        st.markdown("### 🛒 Current Cart")
        if st.session_state.cart:
            cart_df = pd.DataFrame(st.session_state.cart)
            st.dataframe(cart_df, use_container_width=True, hide_index=True)
            grand_total = cart_df["Total"].sum()
            st.markdown(f"### 💰 Grand Total: ₹{grand_total:.2f}")

            payment_mode = st.selectbox("Payment Mode", ["Cash", "UPI", "Card"])

            colA, colB = st.columns(2)
            with colA:
                if st.button("✅ Confirm & Bill Order"):
                    now = datetime.now()
                    order_id = now.strftime("%Y%m%d%H%M%S")
                    rows = []
                    for item in st.session_state.cart:
                        rows.append(
                            {
                                "Order_ID": order_id,
                                "Date": now.strftime("%Y-%m-%d"),
                                "Time": now.strftime("%H:%M:%S"),
                                "Item_Name": item["Item_Name"],
                                "Category": item["Category"],
                                "Quantity": item["Quantity"],
                                "Price": item["Price"],
                                "Total": item["Total"],
                                "Payment_Mode": payment_mode,
                            }
                        )
                    save_order_rows(pd.DataFrame(rows))
                    st.session_state.cart = []
                    st.success(f"Order #{order_id} billed successfully!")
                    st.balloons()
            with colB:
                if st.button("🗑️ Clear Cart"):
                    st.session_state.cart = []
                    st.info("Cart cleared.")
        else:
            st.info("Cart is empty. Add items from the left panel.")

# ========================================================================
# PAGE 2: MENU MANAGEMENT
# ========================================================================
elif page == "📋 Menu Management":
    st.subheader("Manage Menu Items")

    st.markdown("#### Current Menu")
    st.dataframe(menu_df, use_container_width=True, hide_index=True)

    st.markdown("#### ➕ Add a New Item")
    with st.form("add_item_form", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns(4)
        new_name = c1.text_input("Item Name")
        new_category = c2.text_input("Category")
        new_price = c3.number_input("Price (₹)", min_value=1, value=100)
        new_stock = c4.number_input("Stock", min_value=0, value=20)
        submitted = st.form_submit_button("Add Item")

        if submitted and new_name:
            new_id = int(menu_df["Item_ID"].max()) + 1 if not menu_df.empty else 1
            new_row = pd.DataFrame(
                [{
                    "Item_ID": new_id,
                    "Item_Name": new_name,
                    "Category": new_category,
                    "Price": new_price,
                    "Stock": new_stock,
                }]
            )
            updated_menu = pd.concat([menu_df, new_row], ignore_index=True)
            updated_menu.to_csv(MENU_FILE, index=False)
            st.cache_data.clear()
            st.success(f"Added '{new_name}' to the menu.")
            st.rerun()

    st.markdown("#### ❌ Remove an Item")
    remove_choice = st.selectbox("Select item to remove", menu_df["Item_Name"].tolist())
    if st.button("Remove Item"):
        updated_menu = menu_df[menu_df["Item_Name"] != remove_choice]
        updated_menu.to_csv(MENU_FILE, index=False)
        st.cache_data.clear()
        st.success(f"Removed '{remove_choice}' from the menu.")
        st.rerun()

# ========================================================================
# PAGE 3: INVENTORY
# ========================================================================
elif page == "📦 Inventory":
    st.subheader("Inventory Overview")

    low_stock_threshold = st.slider("Low stock alert threshold", 5, 50, 15)
    low_stock = menu_df[menu_df["Stock"] <= low_stock_threshold]

    col1, col2, col3 = st.columns(3)
    col1.markdown(f'<div class="metric-card"><h4>Total Items</h4><h2>{len(menu_df)}</h2></div>', unsafe_allow_html=True)
    col2.markdown(f'<div class="metric-card"><h4>Total Stock Units</h4><h2>{int(menu_df["Stock"].sum())}</h2></div>', unsafe_allow_html=True)
    col3.markdown(f'<div class="metric-card"><h4>Low Stock Items</h4><h2>{len(low_stock)}</h2></div>', unsafe_allow_html=True)

    st.markdown("#### ⚠️ Items Running Low")
    if low_stock.empty:
        st.success("All items are sufficiently stocked.")
    else:
        st.dataframe(low_stock, use_container_width=True, hide_index=True)

    fig_stock = px.bar(
        menu_df.sort_values("Stock"),
        x="Item_Name", y="Stock", color="Category",
        title="Stock Levels by Item",
    )
    st.plotly_chart(fig_stock, use_container_width=True)

# ========================================================================
# PAGE 4: SALES DASHBOARD
# ========================================================================
elif page == "📊 Sales Dashboard":
    st.subheader("Sales Analytics")

    orders_df = load_orders()

    if orders_df.empty:
        st.info("No orders have been placed yet. Go to 'Place Order' to bill your first order.")
    else:
        orders_df["Date"] = pd.to_datetime(orders_df["Date"])

        # ---------------- SIDEBAR FILTERS ----------------
        st.sidebar.markdown("### 🔍 Sales Filters")
        categories = st.sidebar.multiselect(
            "Category", options=sorted(orders_df["Category"].unique()),
            default=sorted(orders_df["Category"].unique()),
        )
        date_range = st.sidebar.date_input(
            "Date range",
            value=(orders_df["Date"].min().date(), orders_df["Date"].max().date()),
        )
        payment_modes = st.sidebar.multiselect(
            "Payment Mode", options=sorted(orders_df["Payment_Mode"].unique()),
            default=sorted(orders_df["Payment_Mode"].unique()),
        )

        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range
        else:
            start_date = end_date = date_range

        filtered = orders_df[
            (orders_df["Category"].isin(categories)) &
            (orders_df["Payment_Mode"].isin(payment_modes)) &
            (orders_df["Date"].dt.date >= start_date) &
            (orders_df["Date"].dt.date <= end_date)
        ]

        # ---------------- SUMMARY METRICS ----------------
        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(f'<div class="metric-card"><h4>Total Revenue</h4><h2>₹{filtered["Total"].sum():,.0f}</h2></div>', unsafe_allow_html=True)
        c2.markdown(f'<div class="metric-card"><h4>Orders Placed</h4><h2>{filtered["Order_ID"].nunique()}</h2></div>', unsafe_allow_html=True)
        c3.markdown(f'<div class="metric-card"><h4>Items Sold</h4><h2>{int(filtered["Quantity"].sum())}</h2></div>', unsafe_allow_html=True)
        avg_order = filtered.groupby("Order_ID")["Total"].sum().mean() if not filtered.empty else 0
        c4.markdown(f'<div class="metric-card"><h4>Avg Order Value</h4><h2>₹{avg_order:,.0f}</h2></div>', unsafe_allow_html=True)

        st.markdown("#### 📄 Filtered Order Records")
        st.dataframe(filtered, use_container_width=True, hide_index=True)

        # ---------------- DOWNLOAD BUTTON ----------------
        csv_data = filtered.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Filtered Sales Data as CSV",
            data=csv_data,
            file_name="filtered_sales_data.csv",
            mime="text/csv",
        )

        # ---------------- VISUALIZATIONS ----------------
        st.markdown("### 📈 Visual Insights")

        v1, v2 = st.columns(2)
        with v1:
            revenue_by_item = filtered.groupby("Item_Name")["Total"].sum().reset_index().sort_values("Total", ascending=False).head(10)
            fig1 = px.bar(revenue_by_item, x="Item_Name", y="Total", title="Top 10 Items by Revenue", color="Total")
            st.plotly_chart(fig1, use_container_width=True)

        with v2:
            cat_dist = filtered.groupby("Category")["Total"].sum().reset_index()
            fig2 = px.pie(cat_dist, names="Category", values="Total", title="Revenue Share by Category", hole=0.4)
            st.plotly_chart(fig2, use_container_width=True)

        v3, v4 = st.columns(2)
        with v3:
            fig3 = px.histogram(filtered, x="Total", nbins=20, title="Distribution of Order Line Totals")
            st.plotly_chart(fig3, use_container_width=True)

        with v4:
            daily_sales = filtered.groupby(filtered["Date"].dt.date)["Total"].sum().reset_index()
            fig4 = px.line(daily_sales, x="Date", y="Total", markers=True, title="Revenue Trend Over Time")
            st.plotly_chart(fig4, use_container_width=True)

        fig5 = px.scatter(
            filtered, x="Quantity", y="Total", color="Category", size="Total",
            hover_data=["Item_Name"], title="Quantity vs Revenue per Order Line",
        )
        st.plotly_chart(fig5, use_container_width=True)

# ----------------------------------------------------------------------
# FOOTER
# ----------------------------------------------------------------------
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:gray;'>Cafe Management System · Built with Streamlit</p>",
    unsafe_allow_html=True,
)
