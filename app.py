import streamlit as st
import sqlite3
from datetime import datetime, date, timedelta

# Database connection
conn = sqlite3.connect("bakeboard.db", check_same_thread=False)
c = conn.cursor()

# Create table
c.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    cake_type TEXT,
    delivery_date TEXT,
    delivery_time TEXT,
    is_paid INTEGER,
    created_at TEXT
)
""")
conn.commit()

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
image_path = BASE_DIR / "logo.png"

st.image(image_path, width=200)
st.title("BakeBoard – Kitchen Dashboard")

st.subheader("➕ Quick Add Order")

with st.form("add_order"):
    name = st.text_input("Customer Name")
    cake = st.text_input("Cake Type")
    d_date = st.date_input("Delivery Date")
    d_time = st.text_input("Delivery Time")
    paid = st.checkbox("Advance Paid?")
    submit = st.form_submit_button("Add Order")

    if submit:
        c.execute("""
        INSERT INTO orders 
        (customer_name, cake_type, delivery_date, delivery_time, is_paid, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (name, cake, str(d_date), d_time, int(paid), str(datetime.now())))
        conn.commit()
        st.success("Order Added Successfully!")

st.subheader("📅 Orders Overview")

c.execute("SELECT * FROM orders ORDER BY delivery_date ASC")
orders = c.fetchall()

today = date.today()
tomorrow = today + timedelta(days=1)

for order in orders:
    order_date = datetime.strptime(order[3], "%Y-%m-%d").date()

    if order_date == today:
        color = "🔴 TODAY"
    elif order_date == tomorrow:
        color = "🟡 TOMORROW"
    else:
        color = "🟢 UPCOMING"

    paid_status = "✅ PAID" if order[5] == 1 else "❌ UNPAID"

    col1, col2 = st.columns([4,1])

    with col1:
        st.write(f"{color} | {order[1]} | {order[2]} | {order[4]} | {paid_status}")

    with col2:
        if st.button("Toggle Paid", key=order[0]):
            new_status = 0 if order[5] == 1 else 1
            c.execute("UPDATE orders SET is_paid=? WHERE id=?", (new_status, order[0]))
            conn.commit()
            st.rerun()
st.markdown("""
<style>
.stButton button {
    height: 50px;
    font-size: 18px;
}
</style>
""", unsafe_allow_html=True)
