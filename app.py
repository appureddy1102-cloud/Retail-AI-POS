
import streamlit as st
import pandas as pd
import sqlite3
import uuid
from pathlib import Path
from datetime import datetime

# ==================================================
# RETAIL AI POS - MAIN APPLICATION
# ==================================================

st.set_page_config(
    page_title="Retail AI POS",
    page_icon="🛒",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "retail_pos.db"
BASKET_FILE = BASE_DIR / "basket_analysis_data.csv"


# ==================================================
# DATABASE FUNCTIONS
# ==================================================

def get_connection():
    return sqlite3.connect(str(DB_PATH), timeout=30)


def load_data(query, params=()):
    try:
        with get_connection() as conn:
            return pd.read_sql_query(query, conn, params=params)
    except Exception:
        return pd.DataFrame()


def get_columns(table):
    try:
        with get_connection() as conn:
            rows = conn.execute(
                f'PRAGMA table_info("{table}")'
            ).fetchall()
        return [row[1] for row in rows]
    except Exception:
        return []


def currency(value):
    return f"₹{float(value):,.2f}"


def first_column(data, candidates, fallback=None):
    for col in candidates:
        if col in data.columns:
            return col
    return fallback


def download_csv(data, filename, label="⬇️ Download CSV"):
    st.download_button(
        label,
        data=data.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv"
    )


# ==================================================
# DATABASE VALIDATION
# ==================================================

if not DB_PATH.exists():
    st.error("retail_pos.db was not found.")
    st.stop()

required_tables = [
    "transactions",
    "transaction_items",
    "products",
    "stores",
    "customers",
    "terminals",
    "inventory"
]

missing = [t for t in required_tables if not get_columns(t)]

if missing:
    st.error(f"Missing database tables: {missing}")
    st.stop()


# ==================================================
# LOAD DATA
# ==================================================

stores = load_data("SELECT * FROM stores")
products = load_data("SELECT * FROM products")
customers = load_data("SELECT * FROM customers")
transactions = load_data("SELECT * FROM transactions")

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "last_receipt" not in st.session_state:
    st.session_state.last_receipt = None

if "basket_itemsets" not in st.session_state:
    st.session_state.basket_itemsets = None

if "basket_rules" not in st.session_state:
    st.session_state.basket_rules = None


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.title("🛒 Retail AI POS")
st.sidebar.caption("Retail Management System")

pages = [
    "Dashboard",
    "POS Terminal",
    "Transactions",
    "Products",
    "Inventory",
    "Promotions",
    "Basket Analysis",
    "Customers",
    "Cashiers",
    "Stores",
    "Analytics",
    "Reports",
    "Admin"
]

page = st.sidebar.radio("Navigation", pages)

st.sidebar.divider()
st.sidebar.success("Database Connected")


# ==================================================
# DASHBOARD
# ==================================================

if page == "Dashboard":

    st.title("📊 Retail Dashboard")
    st.caption("Business performance overview")

    data = load_data("SELECT * FROM transactions")
    product_data = load_data("SELECT * FROM products")
    customer_data = load_data("SELECT * FROM customers")
    store_data = load_data("SELECT * FROM stores")

    if not data.empty:

        revenue_col = first_column(
            data, ["total_amount"]
        )

        revenue = pd.to_numeric(
            data[revenue_col], errors="coerce"
        ).fillna(0).sum()

        count = len(data)
        average = revenue / count if count else 0

        customer_count = (
            data["customer_id"].nunique()
            if "customer_id" in data.columns else 0
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Revenue", currency(revenue))
        c2.metric("Transactions", f"{count:,}")
        c3.metric("Average Order", currency(average))
        c4.metric("Unique Customers", f"{customer_count:,}")

        c5, c6 = st.columns(2)
        c5.metric("Total Stores", len(store_data))
        c6.metric("Total Products", len(product_data))

        st.divider()
        st.subheader("📈 Daily Revenue")

        date_col = first_column(
            data, ["transaction_date"]
        )

        if date_col:
            chart = data.copy()
            chart[date_col] = pd.to_datetime(
                chart[date_col], errors="coerce"
            )
            chart = chart.dropna(subset=[date_col])
            chart["Date"] = chart[date_col].dt.date

            daily = chart.groupby("Date")[
                revenue_col
            ].sum()

            st.line_chart(daily)

        st.subheader("🏬 Store Performance")

        if "store_id" in data.columns:
            store_sales = data.groupby(
                "store_id"
            )[revenue_col].sum().sort_values(
                ascending=False
            )
            st.bar_chart(store_sales)

        st.subheader("🧾 Recent Transactions")

        st.dataframe(
            data.tail(10),
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No transactions available.")


# ==================================================
# POS TERMINAL
# ==================================================

elif page == "POS Terminal":

    st.title("🛒 POS Billing Terminal")

    if stores.empty or products.empty:
        st.error("Stores or products are unavailable.")
        st.stop()

    store_options = {}

    for _, row in stores.iterrows():
        name = str(row.get(
            "store_name",
            row.get("name", row["store_id"])
        ))
        store_options[name] = row["store_id"]

    selected_store = st.selectbox(
        "Select Store", list(store_options.keys())
    )

    store_id = store_options[selected_store]

    customer_options = {"Walk-in Customer": None}

    for _, row in customers.iterrows():
        name = str(row.get(
            "customer_name",
            row.get("name", row["customer_id"])
        ))
        customer_options[name] = row["customer_id"]

    selected_customer = st.selectbox(
        "Select Customer", list(customer_options.keys())
    )

    customer_id = customer_options[selected_customer]

    st.divider()
    st.subheader("🔍 Product Search")

    name_col = first_column(
        products,
        ["product_name", "name", "product_id"],
        "product_id"
    )

    if "selling_price" not in products.columns:
        st.error("Selling price column is missing.")
        st.stop()

    search = st.text_input("Search product")

    filtered = products.copy()

    if search:
        filtered = filtered[
            filtered[name_col].astype(str).str.contains(
                search, case=False, na=False
            )
            |
            filtered["product_id"].astype(str).str.contains(
                search, case=False, na=False
            )
        ]

    if not filtered.empty:

        options = {}

        for _, row in filtered.head(100).iterrows():
            label = (
                f"{row[name_col]} | "
                f"{currency(row['selling_price'])}"
            )
            options[label] = row["product_id"]

        selected = st.selectbox(
            "Choose Product", list(options.keys())
        )

        product_id = options[selected]

        quantity = st.number_input(
            "Quantity", min_value=1, value=1, step=1
        )

        if st.button("➕ Add to Cart"):

            st.session_state.cart[product_id] = (
                st.session_state.cart.get(product_id, 0)
                + int(quantity)
            )

            st.success("Product added to cart.")

    else:
        st.warning("No matching products.")

    # CART

    st.divider()
    st.subheader("🛍️ Shopping Cart")

    cart_rows = []
    total = 0.0

    for pid, qty in st.session_state.cart.items():

        match = products[
            products["product_id"] == pid
        ]

        if match.empty:
            continue

        product = match.iloc[0]
        price = float(product["selling_price"])
        amount = price * qty
        total += amount

        cart_rows.append({
            "Product ID": pid,
            "Product": str(product[name_col]),
            "Quantity": qty,
            "Unit Price": currency(price),
            "Total": currency(amount)
        })

    if cart_rows:

        st.dataframe(
            pd.DataFrame(cart_rows),
            width="stretch",
            hide_index=True
        )

        st.metric("Subtotal", currency(total))

        if st.button("🗑️ Clear Cart"):
            st.session_state.cart = {}
            st.rerun()

        payment = st.selectbox(
            "Payment Method",
            ["Cash", "Card", "UPI", "Wallet"]
        )

        if st.button("✅ Complete Sale", type="primary"):

            transaction_id = (
                "TXN" + uuid.uuid4().hex[:12].upper()
            )

            now = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            terminal = load_data(
                "SELECT terminal_id FROM terminals "
                "WHERE store_id = ? LIMIT 1",
                (store_id,)
            )

            if terminal.empty:
                st.error("No terminal found for this store.")

            else:

                terminal_id = terminal.iloc[0]["terminal_id"]

                try:

                    with get_connection() as conn:

                        for pid, qty in st.session_state.cart.items():

                            stock = conn.execute(
                                """
                                SELECT inventory_id,
                                       stock_quantity,
                                       reserved_quantity
                                FROM inventory
                                WHERE store_id = ?
                                  AND product_id = ?
                                """,
                                (store_id, pid)
                            ).fetchall()

                            if len(stock) != 1:
                                raise ValueError(
                                    f"Inventory record missing or duplicated: {pid}"
                                )

                            inventory_id, stock_qty, reserved = stock[0]

                            available = int(stock_qty) - int(reserved)

                            if available < int(qty):
                                raise ValueError(
                                    f"Insufficient stock for {pid}. "
                                    f"Available: {available}"
                                )

                        conn.execute(
                            """
                            INSERT INTO transactions (
                                transaction_id,
                                transaction_date,
                                store_id,
                                terminal_id,
                                customer_id,
                                promotion_id,
                                total_amount,
                                payment_method,
                                transaction_status
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                transaction_id,
                                now,
                                store_id,
                                terminal_id,
                                customer_id,
                                None,
                                total,
                                payment,
                                "Completed"
                            )
                        )

                        for pid, qty in st.session_state.cart.items():

                            product = products[
                                products["product_id"] == pid
                            ].iloc[0]

                            price = float(product["selling_price"])
                            line_total = price * int(qty)

                            stock = conn.execute(
                                """
                                SELECT inventory_id
                                FROM inventory
                                WHERE store_id = ? AND product_id = ?
                                """,
                                (store_id, pid)
                            ).fetchone()

                            inventory_id = stock[0]

                            item_id = (
                                "ITEM" + uuid.uuid4().hex[:12].upper()
                            )

                            conn.execute(
                                """
                                INSERT INTO transaction_items (
                                    transaction_item_id,
                                    transaction_id,
                                    product_id,
                                    quantity,
                                    unit_price,
                                    discount_percent,
                                    line_total
                                )
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    item_id,
                                    transaction_id,
                                    pid,
                                    int(qty),
                                    price,
                                    0,
                                    line_total
                                )
                            )

                            conn.execute(
                                """
                                UPDATE inventory
                                SET stock_quantity = stock_quantity - ?
                                WHERE inventory_id = ?
                                """,
                                (int(qty), inventory_id)
                            )

                    st.session_state.last_receipt = {
                        "transaction_id": transaction_id,
                        "date": now,
                        "store": selected_store,
                        "customer": selected_customer,
                        "payment": payment,
                        "items": cart_rows,
                        "total": total
                    }

                    st.session_state.cart = {}

                    st.success("Sale completed successfully!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Unable to save sale: {error}")

    else:
        st.info("Your shopping cart is empty.")

    # RECEIPT

    receipt = st.session_state.last_receipt

    if receipt:

        st.divider()
        st.subheader("🧾 Last Sale Receipt")

        st.write("Transaction ID:", receipt["transaction_id"])
        st.write("Date:", receipt["date"])
        st.write("Store:", receipt["store"])
        st.write("Customer:", receipt["customer"])
        st.write("Payment:", receipt["payment"])

        st.dataframe(
            pd.DataFrame(receipt["items"]),
            width="stretch",
            hide_index=True
        )

        st.subheader(
            f"Total: {currency(receipt['total'])}"
        )

        receipt_text = (
            "RETAIL POS RECEIPT\n"
            f"Transaction ID: {receipt['transaction_id']}\n"
            f"Date: {receipt['date']}\n"
            f"Store: {receipt['store']}\n"
            f"Customer: {receipt['customer']}\n"
            f"Payment: {receipt['payment']}\n"
            f"Total: {currency(receipt['total'])}\n"
        )

        st.download_button(
            "⬇️ Download Receipt",
            data=receipt_text,
            file_name=f"{receipt['transaction_id']}.txt",
            mime="text/plain"
        )


# ==================================================
# TRANSACTIONS
# ==================================================

elif page == "Transactions":

    st.title("🧾 Transactions")

    data = load_data(
        "SELECT * FROM transactions "
        "ORDER BY transaction_date DESC"
    )

    st.metric("Total Transactions", len(data))

    st.dataframe(
        data, width="stretch", hide_index=True
    )

    download_csv(data, "transactions_report.csv")


# ==================================================
# PRODUCTS
# ==================================================

elif page == "Products":

    st.title("📦 Products")

    data = load_data("SELECT * FROM products")

    st.metric("Total Products", len(data))

    search = st.text_input("Search product")

    if search and "product_name" in data.columns:
        data = data[
            data["product_name"].astype(str).str.contains(
                search, case=False, na=False
            )
        ]

    st.dataframe(
        data, width="stretch", hide_index=True
    )

    download_csv(data, "products_report.csv")


# ==================================================
# INVENTORY
# ==================================================

elif page == "Inventory":

    st.title("📊 Inventory Management")

    data = load_data("SELECT * FROM inventory")
    product_data = load_data("SELECT * FROM products")
    store_data = load_data("SELECT * FROM stores")

    if data.empty:
        st.info("Inventory data unavailable.")

    else:

        data["stock_quantity"] = pd.to_numeric(
            data["stock_quantity"], errors="coerce"
        ).fillna(0)

        data["reserved_quantity"] = pd.to_numeric(
            data["reserved_quantity"], errors="coerce"
        ).fillna(0)

        data["available_stock"] = (
            data["stock_quantity"] - data["reserved_quantity"]
        )

        pname = first_column(
            product_data, ["product_name", "name"]
        )

        if pname:
            data = data.merge(
                product_data[
                    ["product_id", pname]
                ].drop_duplicates("product_id"),
                on="product_id",
                how="left"
            )

        sname = first_column(
            store_data, ["store_name", "name"]
        )

        if sname:
            data = data.merge(
                store_data[
                    ["store_id", sname]
                ].drop_duplicates("store_id"),
                on="store_id",
                how="left"
            )

        store_filter = st.selectbox(
            "Store",
            ["All Stores"] +
            sorted(data["store_id"].astype(str).unique())
        )

        filtered = data.copy()

        if store_filter != "All Stores":
            filtered = filtered[
                filtered["store_id"].astype(str) == store_filter
            ]

        reorder = filtered[
            filtered["reorder_status"].astype(str).str.contains(
                "Reorder", case=False, na=False
            )
        ] if "reorder_status" in filtered.columns else pd.DataFrame()

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Stock",
            f"{int(filtered['stock_quantity'].sum()):,}"
        )
        c2.metric(
            "Reserved Stock",
            f"{int(filtered['reserved_quantity'].sum()):,}"
        )
        c3.metric(
            "Available Stock",
            f"{int(filtered['available_stock'].sum()):,}"
        )
        c4.metric("Reorder Required", len(reorder))

        st.subheader("🚨 Reorder Alerts")
        st.dataframe(
            reorder, width="stretch", hide_index=True
        )

        st.subheader("📦 Complete Inventory")

        search = st.text_input("Search Product ID or Name")

        if search:
            mask = filtered["product_id"].astype(str).str.contains(
                search, case=False, na=False
            )

            if pname and pname in filtered.columns:
                mask |= filtered[pname].astype(str).str.contains(
                    search, case=False, na=False
                )

            filtered = filtered[mask]

        st.dataframe(
            filtered, width="stretch", hide_index=True
        )

        download_csv(filtered, "inventory_report.csv")


# ==================================================
# PROMOTIONS
# ==================================================

elif page == "Promotions":

    st.title("🎯 Promotions Management")

    data = load_data("SELECT * FROM promotions")

    if data.empty:
        st.info("No promotions available.")

    else:

        start_col = first_column(
            data,
            ["start_date", "promotion_start_date",
             "start_datetime", "valid_from"]
        )

        end_col = first_column(
            data,
            ["end_date", "promotion_end_date",
             "end_datetime", "valid_to"]
        )

        name_col = first_column(
            data,
            ["promotion_name", "name", "promotion_title"]
        )

        discount_col = first_column(
            data,
            ["discount_percent", "discount_percentage",
             "discount", "discount_value"]
        )

        today = pd.Timestamp.today().normalize()

        if start_col and end_col:

            data[start_col] = pd.to_datetime(
                data[start_col], errors="coerce"
            )

            data[end_col] = pd.to_datetime(
                data[end_col], errors="coerce"
            )

            data["Promotion Status"] = "Unknown"

            data.loc[
                data[start_col] > today,
                "Promotion Status"
            ] = "Upcoming"

            data.loc[
                (data[start_col] <= today)
                & (data[end_col] >= today),
                "Promotion Status"
            ] = "Active"

            data.loc[
                data[end_col] < today,
                "Promotion Status"
            ] = "Expired"

        else:

            status_col = first_column(
                data, ["status", "promotion_status"]
            )

            data["Promotion Status"] = (
                data[status_col].astype(str).str.title()
                if status_col else "Unknown"
            )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Promotions", len(data))
        c2.metric(
            "Active",
            int((data["Promotion Status"] == "Active").sum())
        )
        c3.metric(
            "Upcoming",
            int((data["Promotion Status"] == "Upcoming").sum())
        )
        c4.metric(
            "Expired",
            int((data["Promotion Status"] == "Expired").sum())
        )

        search = st.text_input("Search Promotion")

        filtered = data.copy()

        if search:
            mask = filtered.astype(str).apply(
                lambda col: col.str.contains(
                    search, case=False, na=False
                )
            ).any(axis=1)
            filtered = filtered[mask]

        status = st.selectbox(
            "Filter Status",
            ["All", "Active", "Upcoming", "Expired", "Unknown"]
        )

        if status != "All":
            filtered = filtered[
                filtered["Promotion Status"] == status
            ]

        st.dataframe(
            filtered, width="stretch", hide_index=True
        )

        if discount_col:

            discounts = pd.to_numeric(
                data[discount_col], errors="coerce"
            ).dropna()

            if not discounts.empty:

                st.subheader("💰 Discount Analysis")

                a, b, c = st.columns(3)

                a.metric("Average Discount", f"{discounts.mean():.2f}")
                b.metric("Highest Discount", f"{discounts.max():.2f}")
                c.metric("Lowest Discount", f"{discounts.min():.2f}")

                st.bar_chart(discounts)

        download_csv(filtered, "promotions_report.csv")


# ==================================================
# BASKET ANALYSIS - FP GROWTH
# ==================================================

elif page == "Basket Analysis":

    st.title("🛍️ Market Basket Analysis")
    st.caption(
        "Discover frequently purchased products using FP-Growth."
    )

    st.info(
        "This analysis uses the separate basket_analysis_data.csv "
        "demo dataset. It does not change POS sales or inventory."
    )

    if not BASKET_FILE.exists():

        st.error("basket_analysis_data.csv was not found.")
        st.write("Keep this CSV file in the same folder as app.py.")

    else:

        try:

            from mlxtend.preprocessing import TransactionEncoder
            from mlxtend.frequent_patterns import (
                fpgrowth,
                association_rules
            )

            basket_data = pd.read_csv(BASKET_FILE)

            required = ["transaction_id", "product_id"]

            if not all(c in basket_data.columns for c in required):
                st.error(
                    "Basket CSV must contain transaction_id and product_id."
                )
                st.stop()

            basket_data["product_id"] = (
                basket_data["product_id"].astype(str)
            )

            basket_data = basket_data.dropna(
                subset=["transaction_id", "product_id"]
            )

            product_name_col = first_column(
                basket_data,
                ["product_name", "product", "product_label"]
            )

            if product_name_col:
                names = (
                    basket_data.drop_duplicates("product_id")
                    .set_index("product_id")[product_name_col]
                    .astype(str).to_dict()
                )
            else:
                names = {
                    pid: pid
                    for pid in basket_data["product_id"].unique()
                }

            basket_data = basket_data.drop_duplicates(
                ["transaction_id", "product_id"]
            )

            transaction_list = (
                basket_data.groupby("transaction_id")["product_id"]
                .apply(list).tolist()
            )

            c1, c2, c3 = st.columns(3)

            c1.metric("Transactions", f"{len(transaction_list):,}")
            c2.metric(
                "Unique Products",
                f"{basket_data['product_id'].nunique():,}"
            )
            c3.metric("Transaction Items", f"{len(basket_data):,}")

            st.divider()
            st.subheader("⚙️ Analysis Settings")

            col1, col2, col3 = st.columns(3)

            with col1:
                min_support = st.slider(
                    "Minimum Support",
                    0.001, 0.10, 0.005, 0.001,
                    format="%.3f"
                )

            with col2:
                min_confidence = st.slider(
                    "Minimum Confidence",
                    0.10, 1.00, 0.10, 0.05
                )

            with col3:
                max_length = st.selectbox(
                    "Maximum Products per Combination",
                    [2, 3, 4],
                    index=1
                )

            if st.button(
                "🚀 Run FP-Growth Analysis",
                type="primary"
            ):

                with st.spinner("Analysing product combinations..."):

                    encoder = TransactionEncoder()

                    encoded = encoder.fit(
                        transaction_list
                    ).transform(
                        transaction_list,
                        sparse=True
                    )

                    matrix = pd.DataFrame.sparse.from_spmatrix(
                        encoded,
                        columns=encoder.columns_
                    )

                    itemsets = fpgrowth(
                        matrix,
                        min_support=min_support,
                        use_colnames=True,
                        max_len=max_length
                    )

                    if itemsets.empty:

                        st.session_state.basket_itemsets = None
                        st.session_state.basket_rules = None

                        st.warning(
                            "No frequent combinations found. "
                            "Reduce Minimum Support."
                        )

                    else:

                        itemsets["Products"] = itemsets[
                            "itemsets"
                        ].apply(
                            lambda items: ", ".join(
                                names.get(x, x)
                                for x in sorted(items)
                            )
                        )

                        if len(itemsets) >= 2:

                            rules = association_rules(
                                itemsets,
                                metric="confidence",
                                min_threshold=min_confidence
                            )

                        else:
                            rules = pd.DataFrame()

                        if not rules.empty:

                            rules["Antecedents"] = rules[
                                "antecedents"
                            ].apply(
                                lambda items: ", ".join(
                                    names.get(x, x)
                                    for x in sorted(items)
                                )
                            )

                            rules["Consequents"] = rules[
                                "consequents"
                            ].apply(
                                lambda items: ", ".join(
                                    names.get(x, x)
                                    for x in sorted(items)
                                )
                            )

                            rules = rules.sort_values(
                                "lift", ascending=False
                            )

                        st.session_state.basket_itemsets = itemsets
                        st.session_state.basket_rules = rules

                        st.success(
                            "FP-Growth analysis completed successfully!"
                        )

            # DISPLAY RESULTS

            if st.session_state.basket_itemsets is not None:

                itemsets = st.session_state.basket_itemsets
                rules = st.session_state.basket_rules

                st.divider()
                st.subheader("📊 Frequent Product Combinations")

                display = itemsets[
                    ["Products", "support", "itemsets"]
                ].copy()

                display["Number of Products"] = (
                    display["itemsets"].apply(len)
                )

                display["Support (%)"] = (
                    display["support"] * 100
                ).round(2)

                display = display[
                    [
                        "Products",
                        "Number of Products",
                        "Support (%)"
                    ]
                ].sort_values(
                    "Support (%)", ascending=False
                )

                st.dataframe(
                    display,
                    width="stretch",
                    hide_index=True
                )

                download_csv(
                    display,
                    "frequent_product_itemsets.csv",
                    "⬇️ Download Frequent Itemsets"
                )

                st.divider()
                st.subheader("🔗 Product Association Rules")

                if rules.empty:

                    st.warning(
                        "No rules meet this confidence level. "
                        "Try lowering Minimum Confidence."
                    )

                else:

                    rule_display = rules[
                        [
                            "Antecedents",
                            "Consequents",
                            "support",
                            "confidence",
                            "lift"
                        ]
                    ].copy()

                    rule_display["support"] = (
                        rule_display["support"] * 100
                    ).round(2)

                    rule_display["confidence"] = (
                        rule_display["confidence"] * 100
                    ).round(2)

                    rule_display["lift"] = (
                        rule_display["lift"].round(3)
                    )

                    rule_display.columns = [
                        "Products Purchased",
                        "Products Also Purchased",
                        "Support (%)",
                        "Confidence (%)",
                        "Lift"
                    ]

                    st.dataframe(
                        rule_display,
                        width="stretch",
                        hide_index=True
                    )

                    st.subheader("🏆 Top 10 Product Associations")

                    top = rules.head(10).copy()

                    top["Association"] = (
                        top["Antecedents"]
                        + " → "
                        + top["Consequents"]
                    )

                    st.bar_chart(
                        top.set_index("Association")["lift"]
                    )

                    best = rules.iloc[0]

                    st.subheader("💡 Association Insights")

                    st.write(
                        f"**Strongest association:** "
                        f"{best['Antecedents']} → "
                        f"{best['Consequents']}"
                    )

                    st.write(
                        f"**Confidence:** "
                        f"{best['confidence'] * 100:.2f}%"
                    )

                    st.write(
                        f"**Lift:** {best['lift']:.3f}"
                    )

                    if best["lift"] > 1:
                        st.success(
                            "Positive association: these products "
                            "occur together more often than expected "
                            "under independence."
                        )
                    elif best["lift"] < 1:
                        st.info("Negative association.")
                    else:
                        st.info("Approximately independent association.")

                    download_csv(
                        rule_display,
                        "basket_analysis_rules.csv",
                        "⬇️ Download Association Rules"
                    )

                st.divider()
                st.subheader("📘 Understanding the Results")

                st.markdown(
                    """
                    - **Support:** Percentage of baskets containing
                      the product combination.
                    - **Confidence:** Probability of buying the
                      consequent when the antecedent is purchased.
                    - **Lift:** Strength of association compared
                      with independent purchasing.

                    **Lift interpretation**
                    - Greater than 1: Positive association.
                    - Equal to 1: No additional association.
                    - Less than 1: Negative association.
                    """
                )

        except ImportError:
            st.error("Install mlxtend using:")
            st.code("python -m pip install mlxtend")

        except Exception as error:
            st.error(f"Basket Analysis Error: {error}")


# ==================================================
# CUSTOMERS
# ==================================================

elif page == "Customers":

    st.title("👥 Customers")

    data = load_data("SELECT * FROM customers")

    st.metric("Total Customers", len(data))

    st.dataframe(
        data, width="stretch", hide_index=True
    )

    download_csv(data, "customers_report.csv")


# ==================================================
# CASHIERS
# ==================================================

elif page == "Cashiers":

    st.title("👨‍💼 Cashiers")

    data = load_data("SELECT * FROM cashiers")

    st.metric("Total Cashiers", len(data))

    st.dataframe(
        data, width="stretch", hide_index=True
    )


# ==================================================
# STORES
# ==================================================

elif page == "Stores":

    st.title("🏬 Stores")

    data = load_data("SELECT * FROM stores")

    st.metric("Total Stores", len(data))

    st.dataframe(
        data, width="stretch", hide_index=True
    )


# ==================================================
# ANALYTICS
# ==================================================

elif page == "Analytics":

    st.title("📈 Retail Analytics")

    data = load_data(
        """
        SELECT
            store_id,
            COUNT(*) AS total_transactions,
            SUM(total_amount) AS total_revenue,
            AVG(total_amount) AS average_order
        FROM transactions
        GROUP BY store_id
        ORDER BY total_revenue DESC
        """
    )

    if not data.empty:

        st.subheader("Store-wise Performance")

        st.dataframe(
            data, width="stretch", hide_index=True
        )

        st.bar_chart(
            data.set_index("store_id")["total_revenue"]
        )

    else:
        st.info("No analytics data available.")


# ==================================================
# REPORTS
# ==================================================

elif page == "Reports":

    st.title("📑 Reports")

    data = load_data(
        "SELECT * FROM transactions "
        "ORDER BY transaction_date DESC"
    )

    if not data.empty:

        st.subheader("Transaction Report")

        st.dataframe(
            data, width="stretch", hide_index=True
        )

        download_csv(data, "transaction_report.csv")

    else:
        st.info("No report data available.")


# ==================================================
# ADMIN
# ==================================================

elif page == "Admin":

    st.title("⚙️ Admin")

    st.subheader("Database Information")

    tables = load_data(
        """
        SELECT name
        FROM sqlite_master
        WHERE type='table'
        ORDER BY name
        """
    )

    st.write("Database:", str(DB_PATH))

    st.dataframe(
        tables, width="stretch", hide_index=True
    )

    st.warning(
        "Database inspection only. "
        "No database tables are modified here."
    )


# ==================================================
# FOOTER
# ==================================================

st.sidebar.divider()
st.sidebar.caption("Retail AI POS | Management System")
