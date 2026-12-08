import os
import sys
from html import escape

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

FRONTEND_DIR = os.path.dirname(__file__)
if FRONTEND_DIR not in sys.path:
    sys.path.insert(0, FRONTEND_DIR)

from api_client import API_URL, api
from styles import apply_plot_theme

st.set_page_config(
    page_title="DemandCast",
    page_icon="DC",
    layout="wide",
    initial_sidebar_state="expanded",
)

css_path = os.path.join(FRONTEND_DIR, "styles.css")
with open(css_path, "r", encoding="utf-8") as css_file:
    st.markdown(f"<style>{css_file.read()}</style>", unsafe_allow_html=True)

if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None
if st.session_state.pop("open_alerts", False):
    st.session_state.workspace_navigation = "Alerts"


def page_header(title, subtitle):
    title_col, alerts_col, refresh_col, avatar_col = st.columns([8, 0.75, 0.75, 0.75], gap="small")
    with title_col:
        st.markdown(
            f'<h1 class="dc-page-title">{escape(title)}</h1>'
            f'<p class="dc-page-subtitle">{escape(subtitle)}</p>',
            unsafe_allow_html=True,
        )
    with alerts_col:
        if st.button("⚑", key="global_alerts", help="Open alerts", use_container_width=True):
            st.session_state.open_alerts = True
            st.rerun()
    with refresh_col:
        if st.button("↻", key="global_refresh", help="Refresh this page", use_container_width=True):
            st.rerun()
    with avatar_col:
        user = st.session_state.user or {}
        name = str(user.get("name", "Analyst"))
        initials = "".join(part[0] for part in name.split()[:2] if part).upper() or "DC"
        st.markdown(
            f'<div style="display:flex;justify-content:center;padding-top:4px;">'
            f'<div class="dc-avatar">{escape(initials)}</div></div>',
            unsafe_allow_html=True,
        )


def kpi(icon, label, value, note):
    st.markdown(
        f"""
        <div class="dc-card">
          <div class="dc-kpi-icon">{icon}</div>
          <div class="dc-kpi-label">{label}</div>
          <div class="dc-kpi-value">{value}</div>
          <div class="dc-kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def plot_layout(fig, height=330):
    return apply_plot_theme(fig, height)


def auth_screen():
    left, right = st.columns([1.15, 1])
    with left:
        st.markdown(
            """
            <div class="dc-login-brand">
              <div>
                <div style="font-size:13px;font-weight:800;letter-spacing:.14em;color:#91a8d1;">DEMANDCAST</div>
                <h1>Predict Demand.<br>Optimize Inventory.</h1>
                <p>Plan with confidence using sales intelligence, explainable forecasts and operational inventory recommendations.</p>
              </div>
              <div style="border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:18px;background:rgba(255,255,255,.05);">
                <div style="color:#91a8d1;font-size:12px;margin-bottom:8px;">FORECAST SIGNAL</div>
                <svg width="100%" height="118" viewBox="0 0 520 118" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M8 92 C55 84,78 96,126 70 C174 44,196 67,238 48 C280 29,322 54,362 31 C402 8,454 22,512 12" stroke="#22D3EE" stroke-width="4" stroke-linecap="round"/>
                  <path d="M8 92 C55 84,78 96,126 70 C174 44,196 67,238 48 C280 29,322 54,362 31 C402 8,454 22,512 12 L512 118 L8 118 Z" fill="url(#g)"/>
                  <defs><linearGradient id="g" x1="260" y1="10" x2="260" y2="118"><stop stop-color="#22D3EE" stop-opacity=".24"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></linearGradient></defs>
                </svg>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        with st.container(border=True, key="login-panel"):
            st.markdown("### Welcome to DemandCast")
            st.caption("Sign in to access your supply-chain workspace")
            tab_login, tab_register = st.tabs(["Sign in", "Create account"])

            with tab_login:
                login_email = st.text_input("Email", key="login_email")
                show_login = st.checkbox("Show password", key="show_login")
                login_password = st.text_input(
                    "Password",
                    type="default" if show_login else "password",
                    key="login_password",
                )
                if st.button("Sign in", type="primary", use_container_width=True):
                    if not login_email or not login_password:
                        st.error("Enter your email and password.")
                    else:
                        result = api("POST", "/auth/login", json={"email": login_email, "password": login_password})
                        if result:
                            st.session_state.token = result["token"]
                            st.session_state.user = result["user"]
                            st.success("Signed in successfully.")
                            st.rerun()

            with tab_register:
                name = st.text_input("Full name", key="register_name")
                email = st.text_input("Email", key="register_email")
                show_register = st.checkbox("Show password", key="show_register")
                password = st.text_input(
                    "Password",
                    type="default" if show_register else "password",
                    key="register_password",
                )
                role = st.selectbox("Role", ["analyst", "admin"])
                if st.button("Create account", use_container_width=True):
                    if len(name.strip()) < 2:
                        st.error("Enter a full name.")
                    elif "@" not in email or len(password) < 6:
                        st.error("Enter a valid email and a password with at least 6 characters.")
                    else:
                        result = api(
                            "POST",
                            "/auth/register",
                            json={"name": name, "email": email, "password": password, "role": role},
                        )
                        if result:
                            st.session_state.token = result["token"]
                            st.session_state.user = result["user"]
                            st.success("Account created successfully.")
                            st.rerun()


if not st.session_state.token:
    auth_screen()
    st.stop()


with st.sidebar:
    st.markdown(
        '<div class="dc-brand"><div class="dc-brand-mark">DC</div><div>'
        '<div class="dc-brand-name">DemandCast</div>'
        '<div class="dc-brand-caption">AI Demand Intelligence</div></div></div>',
        unsafe_allow_html=True,
    )
    navigation_icons = {
        "Dashboard": "⌂",
        "Products": "▦",
        "Sales Data": "▤",
        "Inventory": "◫",
        "Forecast Studio": "↗",
        "Model Comparison": "▥",
        "Explainability": "◇",
        "What-If Simulator": "◉",
        "Alerts": "⚑",
        "Reports": "▧",
        "Model Monitoring": "◷",
        "Settings": "⚙",
    }
    nav = st.radio(
        "Workspace",
        list(navigation_icons),
        format_func=lambda page: f"{navigation_icons[page]}  {page}",
        label_visibility="collapsed",
        key="workspace_navigation",
    )
    st.divider()
    user = st.session_state.user or {}
    raw_user_name = str(user.get("name", "Analyst"))
    user_name = escape(raw_user_name)
    user_role = escape(str(user.get("role", "analyst")).title())
    initials = "".join(part[0] for part in raw_user_name.split()[:2] if part).upper() or "DC"
    st.markdown(
        f'<div class="dc-sidebar-user"><div class="dc-avatar">{escape(initials)}</div><div>'
        f'<div class="dc-user-name">{user_name}</div><div class="dc-user-role">{user_role}</div></div></div>',
        unsafe_allow_html=True,
    )
    if st.button("Sign out", use_container_width=True):
        api("POST", "/auth/logout")
        st.session_state.token = None
        st.session_state.user = None
        st.rerun()


if nav == "Dashboard":
    page_header("Executive Dashboard", "A live overview of demand, inventory and operational risk.")
    stats = api("GET", "/dashboard") or {}
    products = api("GET", "/products") or []
    sales = api("GET", "/sales") or []
    inventory = api("GET", "/inventory/recommendations") or []

    kpis = [
        ("●", "Total SKUs", f"{stats.get('products', 0):,}", "Active product catalog"),
        ("⌂", "Stores", f"{stats.get('stores', 0):,}", "Inventory locations"),
        ("▦", "Inventory units", f"{stats.get('total_inventory', 0):,.0f}", "Current on-hand quantity"),
        ("₹", "Inventory value", f"{stats.get('inventory_value', 0):,.0f}", "Cost-based valuation"),
        ("↗", "Forecast base", f"{stats.get('forecasted_demand', 0):,.0f}", "Latest 28-day sales sum"),
        ("!", "Stockout risk", f"{stats.get('stockout_risk', 0):,}", "Locations at zero stock"),
    ]
    for row_start in (0, 3):
        cols = st.columns(3)
        for col, item in zip(cols, kpis[row_start:row_start + 3]):
            with col:
                kpi(*item)

    st.write("")
    left, right = st.columns([1.5, 1])
    with left:
        with st.container(border=True, key="dashboard-demand-card"):
            st.markdown("#### Demand trend")
            if sales:
                sdf = pd.DataFrame(sales)
                sdf["date"] = pd.to_datetime(sdf["date"])
                trend = sdf.groupby("date", as_index=False)["units_sold"].sum()
                fig = go.Figure(go.Scatter(
                    x=trend["date"], y=trend["units_sold"], mode="lines+markers",
                    line=dict(color="#19B5E8", width=3),
                    fill="tozeroy", fillcolor="rgba(25,181,232,.12)",
                ))
                st.plotly_chart(plot_layout(fig), use_container_width=True)
            else:
                st.info("Upload sales data to populate demand trends.")

    with right:
        with st.container(border=True, key="dashboard-inventory-card"):
            st.markdown("#### Inventory health")
            if inventory:
                counts = pd.DataFrame(inventory)["status"].value_counts()
                fig = go.Figure(go.Pie(
                    labels=counts.index, values=counts.values, hole=.68,
                    marker=dict(colors=["#27D6BD", "#F5B85B", "#F06C78"]),
                    textfont=dict(color="#F3F7FC"),
                ))
                fig.update_layout(showlegend=True)
                st.plotly_chart(plot_layout(fig, 330), use_container_width=True)
            else:
                st.info("Inventory health appears after inventory records are added.")

    left, right = st.columns([1, 1])
    with left:
        with st.container(border=True, key="dashboard-category-card"):
            st.markdown("#### Category demand")
            if sales and products:
                product_categories = pd.DataFrame(products)[["sku", "category"]]
                sdf = pd.DataFrame(sales).merge(product_categories, on="sku", how="left")
                category = sdf.groupby("category", as_index=False)["units_sold"].sum().sort_values("units_sold")
                fig = go.Figure(go.Bar(
                    x=category["units_sold"], y=category["category"], orientation="h",
                    marker=dict(color="#19B5E8"),
                ))
                st.plotly_chart(plot_layout(fig), use_container_width=True)
            else:
                st.info("No category demand data available.")

    with right:
        with st.container(border=True, key="dashboard-alerts-card"):
            st.markdown("#### Inventory alerts")
            alerts = [row for row in inventory if row["status"] != "Healthy"]
            if alerts:
                alert_df = pd.DataFrame(alerts)[["sku", "store_code", "current_stock", "reorder_point", "status"]]
                st.dataframe(alert_df, use_container_width=True, hide_index=True)
            else:
                st.success("No active inventory alerts.")

elif nav == "Products":
    page_header("Products & SKUs", "Search, inspect and maintain the product catalog.")
    search = st.text_input("Search SKU or product", placeholder="Search...")
    products = api("GET", "/products", params={"search": search}) or []
    categories = sorted({str(row.get("category", "")) for row in products if row.get("category")})
    category_filter = st.selectbox("Category", ["All categories"] + categories)
    if category_filter != "All categories":
        products = [row for row in products if row.get("category") == category_filter]

    inventory = api("GET", "/inventory") or []
    stock = (
        pd.DataFrame(inventory).groupby("sku", as_index=False)["quantity"].sum()
        if inventory
        else pd.DataFrame(columns=["sku", "quantity"])
    )
    product_cols = st.columns(3)
    with product_cols[0]:
        kpi("▦", "Products shown", f"{len(products):,}", "Matching current filters")
    with product_cols[1]:
        kpi("◇", "Categories", f"{len(categories):,}", "In the product catalog")
    with product_cols[2]:
        kpi("▤", "Units on hand", f"{stock['quantity'].sum():,.0f}", "Across recorded inventory")

    if st.button("＋ Add product", type="primary"):
        st.session_state.show_product_form = True

    if st.session_state.get("show_product_form"):
        with st.expander("Product details", expanded=True):
            with st.form("new_product_form"):
                c1, c2, c3 = st.columns(3)
                sku = c1.text_input("SKU")
                name = c2.text_input("Product name")
                category = c3.text_input("Category")
                c1, c2, c3 = st.columns(3)
                brand = c1.text_input("Brand")
                unit_cost = c2.number_input("Unit cost", min_value=0.0, step=1.0)
                selling_price = c3.number_input("Selling price", min_value=0.0, step=1.0)
                c1, c2, c3, c4 = st.columns(4)
                supplier = c1.text_input("Supplier")
                lead_time = c2.number_input("Lead time", min_value=0, value=7)
                minimum_stock = c3.number_input("Minimum stock", min_value=0)
                maximum_stock = c4.number_input("Maximum stock", min_value=0, value=1000)
                safety_stock = st.number_input("Safety stock", min_value=0)
                if st.form_submit_button("Save product", type="primary"):
                    if not sku.strip() or not name.strip() or not category.strip():
                        st.error("SKU, product name and category are required.")
                    else:
                        payload = {
                            "sku": sku, "name": name, "category": category, "brand": brand,
                            "unit_cost": unit_cost, "selling_price": selling_price, "supplier": supplier,
                            "lead_time": lead_time, "minimum_stock": minimum_stock,
                            "maximum_stock": maximum_stock, "safety_stock": safety_stock,
                        }
                        if api("POST", "/products", json=payload):
                            st.success("Product created.")
                            st.session_state.show_product_form = False
                            st.rerun()

    if products:
        df = pd.DataFrame(products)
        if not stock.empty:
            df = df.merge(stock, on="sku", how="left")
        if "quantity" not in df:
            df["quantity"] = 0
        table = df[["id","sku","name","category","brand","unit_cost","selling_price","quantity","lead_time","minimum_stock","maximum_stock"]]
        st.dataframe(table, use_container_width=True, hide_index=True)

        c1, c2 = st.columns([3, 1])
        selected_id = c1.selectbox("Select product for actions", [row["id"] for row in products], format_func=lambda pid: next(f'{row["sku"]} — {row["name"]}' for row in products if row["id"] == pid))
        selected = next(row for row in products if row["id"] == selected_id)
        with c2:
            st.write("")
            edit_mode = st.toggle("Edit selected", value=False)
        if edit_mode:
            with st.expander("Edit product", expanded=True):
                with st.form("edit_product_form"):
                    c1, c2, c3 = st.columns(3)
                    sku = c1.text_input("SKU", value=selected["sku"])
                    name = c2.text_input("Product name", value=selected["name"])
                    category = c3.text_input("Category", value=selected["category"])
                    c1, c2, c3 = st.columns(3)
                    brand = c1.text_input("Brand", value=selected["brand"])
                    unit_cost = c2.number_input("Unit cost", min_value=0.0, value=float(selected["unit_cost"]))
                    selling_price = c3.number_input("Selling price", min_value=0.0, value=float(selected["selling_price"]))
                    c1, c2, c3, c4 = st.columns(4)
                    supplier = c1.text_input("Supplier", value=selected["supplier"])
                    lead_time = c2.number_input("Lead time", min_value=0, value=int(selected["lead_time"]))
                    minimum_stock = c3.number_input("Minimum stock", min_value=0, value=int(selected["minimum_stock"]))
                    maximum_stock = c4.number_input("Maximum stock", min_value=0, value=int(selected["maximum_stock"]))
                    safety_stock = st.number_input("Safety stock", min_value=0, value=int(selected["safety_stock"]))
                    if st.form_submit_button("Update product", type="primary"):
                        payload = {
                            "sku": sku, "name": name, "category": category, "brand": brand,
                            "unit_cost": unit_cost, "selling_price": selling_price, "supplier": supplier,
                            "lead_time": lead_time, "minimum_stock": minimum_stock,
                            "maximum_stock": maximum_stock, "safety_stock": safety_stock,
                        }
                        if api("PUT", f"/products/{selected_id}", json=payload):
                            st.success("Product updated.")
                            st.rerun()
        with st.expander("Delete product"):
            confirm = st.checkbox("I understand this permanently deletes the product record.")
            if st.button("Delete product", disabled=not confirm):
                if api("DELETE", f"/products/{selected_id}") is not None:
                    st.success("Product deleted.")
                    st.rerun()
    else:
        st.info("No products match the current search.")

elif nav == "Sales Data":
    page_header("Sales Data", "Upload, preview and analyze sales history.")
    upload_tab, history_tab = st.tabs(["Upload", "Sales history"])
    with upload_tab:
        with st.container(border=True, key="sales-upload-card"):
            uploaded = st.file_uploader("Upload sales CSV", type=["csv"])
            if uploaded:
                preview = pd.read_csv(uploaded)
                st.markdown("#### File preview")
                st.dataframe(preview.head(20), use_container_width=True, hide_index=True)
                required = {"date", "sku", "store_id", "units_sold", "selling_price"}
                missing = sorted(required - set(preview.columns))
                if missing:
                    st.error("Missing required columns: " + ", ".join(missing))
                else:
                    st.success("Required columns detected.")
                    if st.button("Import sales data", type="primary"):
                        files = {"file": (uploaded.name, uploaded.getvalue(), "text/csv")}
                        try:
                            response = requests.post(
                                f"{API_URL}/sales/upload",
                                headers={"Authorization": f"Bearer {st.session_state.token}"},
                                files=files,
                                timeout=30,
                            )
                            if response.status_code >= 400:
                                try:
                                    st.error(response.json().get("detail", "Upload failed"))
                                except Exception:
                                    st.error("Upload failed")
                            else:
                                summary = response.json()
                                c1, c2, c3 = st.columns(3)
                                c1.metric("Inserted", summary["inserted"])
                                c2.metric("Duplicates", summary["duplicates"])
                                c3.metric("Invalid", summary["invalid"])
                                st.success("CSV import completed.")
                        except requests.RequestException as exc:
                            st.error(f"Upload failed: {exc}")
    with history_tab:
        with st.container(border=True, key="sales-history-card"):
            sales = api("GET", "/sales") or []
            if sales:
                sdf = pd.DataFrame(sales)
                c1, c2 = st.columns(2)
                sku_filter = c1.selectbox("Product SKU", ["All"] + sorted(sdf["sku"].unique().tolist()))
                store_filter = c2.selectbox("Store", ["All"] + sorted(sdf["store_code"].unique().tolist()))
                filtered = sdf.copy()
                if sku_filter != "All":
                    filtered = filtered[filtered["sku"] == sku_filter]
                if store_filter != "All":
                    filtered = filtered[filtered["store_code"] == store_filter]
                sales_kpis = st.columns(3)
                with sales_kpis[0]:
                    kpi("▤", "Sales records", f"{len(filtered):,}", "Rows in this selection")
                with sales_kpis[1]:
                    kpi("↗", "Units sold", f"{filtered['units_sold'].sum():,.0f}", "Filtered historical demand")
                with sales_kpis[2]:
                    kpi("⌂", "Stores", f"{filtered['store_code'].nunique():,}", "Represented in this selection")
                st.dataframe(filtered, use_container_width=True, hide_index=True)
                trend = filtered.copy()
                trend["date"] = pd.to_datetime(trend["date"])
                trend = trend.groupby("date", as_index=False)["units_sold"].sum()
                fig = go.Figure(go.Scatter(x=trend["date"], y=trend["units_sold"], mode="lines", line=dict(color="#19B5E8", width=3)))
                st.plotly_chart(plot_layout(fig), use_container_width=True)
            else:
                st.info("No sales records are available.")

elif nav == "Inventory":
    page_header("Inventory Control Centre", "Operational recommendations calculated from actual stock and sales.")
    recommendations = api("GET", "/inventory/recommendations") or []
    inventory = api("GET", "/inventory") or []
    inventory_kpis = [
        ("▦", "Inventory records", f"{len(inventory):,}", "Tracked SKU locations"),
        ("✓", "Healthy", f"{sum(r['status'] == 'Healthy' for r in recommendations):,}", "Within recommended range"),
        ("!", "Stockout risk", f"{sum(r['status'] == 'Stockout risk' for r in recommendations):,}", "Needs replenishment review"),
        ("↗", "Overstock risk", f"{sum(r['status'] == 'Overstock risk' for r in recommendations):,}", "Above target inventory"),
    ]
    for row_start in (0, 2):
        cols = st.columns(2)
        for col, item in zip(cols, inventory_kpis[row_start:row_start + 2]):
            with col:
                kpi(*item)

    with st.container(border=True, key="inventory-recommendations-card"):
        st.markdown("#### Stock distribution and recommendations")
        if recommendations:
            df = pd.DataFrame(recommendations)
            fig = go.Figure(go.Bar(
                x=df["sku"], y=df["current_stock"], name="Current stock",
                marker=dict(color="#19B5E8"),
            ))
            fig.add_trace(go.Bar(
                x=df["sku"], y=df["reorder_point"], name="Reorder point",
                marker=dict(color="#27D6BD"),
            ))
            st.plotly_chart(plot_layout(fig), use_container_width=True)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("Inventory recommendations appear after inventory records are added.")

    with st.expander("Set inventory quantity"):
        c1, c2, c3 = st.columns(3)
        sku = c1.text_input("SKU", key="inventory_sku")
        store = c2.text_input("Store ID", value="S001", key="inventory_store")
        quantity = c3.number_input("Quantity", min_value=0, value=0)
        if st.button("Save inventory", type="primary"):
            if not sku:
                st.error("Enter an SKU.")
            elif api("POST", "/inventory", json={"sku": sku, "store_code": store, "quantity": quantity}) is not None:
                st.success("Inventory quantity saved.")
                st.rerun()

elif nav == "Forecast Studio":
    page_header("Demand Forecasting Studio", "Generate forecasts using implemented baseline models.")
    products = api("GET", "/products") or []
    if not products:
        st.info("Add products and sales data before forecasting.")
    else:
        with st.container(border=True, key="forecast-controls-card"):
            st.markdown("#### Forecast configuration")
            c1, c2, c3, c4 = st.columns([2, 1, 1, 1.5])
            sku = c1.selectbox("Product SKU", [row["sku"] for row in products], format_func=lambda value: f"{value} — {next((row['name'] for row in products if row['sku'] == value), value)}")
            store = c2.text_input("Store", value="S001")
            horizon = c3.select_slider("Horizon", options=[7, 14, 28], value=14)
            model = c4.selectbox(
                "Model",
                [
                    ("moving_average", "Moving Average — implemented"),
                    ("naive", "Naive — implemented"),
                    ("seasonal_naive", "Seasonal Naive — implemented"),
                    ("random_forest", "Random Forest — train, then predict"),
                    ("xgboost", "XGBoost — train, then predict"),
                    ("arima", "ARIMA — train, then predict"),
                    ("sarima", "SARIMA — train, then predict"),
                    ("tft", "TFT — future enhancement"),
                ],
                format_func=lambda item: item[1],
            )[0]

            implemented = {"moving_average", "naive", "seasonal_naive", "random_forest", "xgboost", "arima", "sarima"}
            if model not in implemented:
                st.warning("This model is not implemented in the current backend. No prediction will be generated.")
            elif st.button("Generate forecast", type="primary", use_container_width=True):
                result = api("POST", "/forecast/predict", json={"sku": sku, "store_code": store, "horizon": horizon, "model": model})
                if result:
                    forecast_df = pd.DataFrame(result["points"])
                    forecast_df["date"] = pd.to_datetime(forecast_df["date"])
                    sales = api("GET", "/sales", params={"sku": sku, "store_code": store}) or []
                    fig = go.Figure()
                    if sales:
                        hist = pd.DataFrame(sales)
                        hist["date"] = pd.to_datetime(hist["date"])
                        hist = hist.groupby("date", as_index=False)["units_sold"].sum()
                        fig.add_trace(go.Scatter(x=hist["date"], y=hist["units_sold"], mode="lines", name="Historical sales", line=dict(color="#A5B5C7", width=2)))
                    fig.add_trace(go.Scatter(
                        x=forecast_df["date"], y=forecast_df["upper"], mode="lines",
                        line=dict(width=0), name="Upper estimate", hovertemplate="%{y:.2f}",
                    ))
                    fig.add_trace(go.Scatter(
                        x=forecast_df["date"], y=forecast_df["lower"], mode="lines",
                        line=dict(width=0), fill="tonexty", fillcolor="rgba(25,181,232,.15)",
                        name="Lower estimate", hovertemplate="%{y:.2f}",
                    ))
                    fig.add_trace(go.Scatter(
                        x=forecast_df["date"], y=forecast_df["point"], mode="lines+markers",
                        name="Forecast point", line=dict(color="#19B5E8", width=3),
                    ))
                    st.plotly_chart(plot_layout(fig, 430), use_container_width=True)
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Average forecast", f"{forecast_df['point'].mean():,.2f}")
                    c2.metric("Lower estimate", f"{forecast_df['lower'].mean():,.2f}")
                    c3.metric("Upper estimate", f"{forecast_df['upper'].mean():,.2f}")
                    st.caption("Lower and upper estimates are model uncertainty bands, not calibrated P10/P50/P90 quantiles.")
                    st.dataframe(forecast_df, use_container_width=True, hide_index=True)

elif nav == "Model Comparison":
    page_header("Model Comparison", "Only completed chronological validations appear here.")
    with st.container(border=True, key="model-comparison-card"):
        products = api("GET", "/products") or []
        c1, c2, c3 = st.columns(3)
        sku = c1.selectbox("Training SKU", ["All"] + [p["sku"] for p in products])
        store = c2.text_input("Training store", value="")
        model = c3.selectbox("Model", ["moving_average", "naive", "seasonal_naive", "random_forest", "xgboost", "arima", "sarima"])
        if st.button("Train selected model", type="primary"):
            payload = {"model": model, "horizon": 14}
            if sku != "All":
                payload["sku"] = sku
            if store.strip():
                payload["store_code"] = store.strip()
            result = api("POST", "/models/train", json=payload)
            if result:
                st.success(f"{result['model']} training completed: MAE {result['mae']:.4f}, RMSE {result['rmse']:.4f}")
        runs = api("GET", "/models") or []
        if runs:
            df = pd.DataFrame(runs)
            st.dataframe(df, use_container_width=True, hide_index=True)
            measured = df[df["status"] == "trained"].copy()
            if not measured.empty:
                metric = "wape" if measured["wape"].notna().any() else "mae"
                best = measured.loc[measured[metric].idxmin()]
                st.success(f"Best completed result: {best['model_name']} ({metric.upper()} = {best[metric]:.4f})")
        else:
            st.info("No measured chronological validations have been recorded.")

elif nav == "Explainability":
    page_header("Explainability Centre", "Measured explanations are shown only when supported by a trained model.")
    with st.container(border=True, key="explainability-card"):
        runs = api("GET", "/models") or []
        explainable = [row for row in runs if row["status"] == "trained" and row["model_name"] in {"random_forest", "xgboost"}]
        if explainable:
            choice = st.selectbox("Trained model", explainable, format_func=lambda row: f"{row['model_name']} {row['version']}")
            explanation = api("GET", f"/models/{choice['id']}/explain")
            if explanation:
                importance = pd.DataFrame(explanation["global_feature_importance"])
                if not importance.empty:
                    fig = go.Figure(go.Bar(x=importance["importance"], y=importance["feature"], orientation="h",
                                           marker=dict(color="#19B5E8")))
                    st.markdown("#### Global feature attribution")
                    st.plotly_chart(plot_layout(fig), use_container_width=True)
                st.caption(explanation["disclaimer"])
        sales = api("GET", "/sales") or []
        if sales:
            sdf = pd.DataFrame(sales)
            sdf["date"] = pd.to_datetime(sdf["date"])
            sdf["day"] = sdf["date"].dt.day_name()
            weekly = sdf.groupby("day", as_index=False)["units_sold"].sum()
            order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
            weekly["day"] = pd.Categorical(weekly["day"], categories=order, ordered=True)
            weekly = weekly.sort_values("day")
            fig = go.Figure(go.Bar(x=weekly["day"], y=weekly["units_sold"], marker=dict(color="#19B5E8")))
            st.markdown("#### Observed day-of-week sales")
            st.plotly_chart(plot_layout(fig), use_container_width=True)
            st.caption("This chart reflects measured historical sales patterns, not a trained causal feature attribution.")
        else:
            st.info("No sales history is available for seasonal pattern analysis.")
        st.warning("SHAP explanations are unavailable until a trained XGBoost model exists. TFT attention and variable selection are unavailable until genuine TFT training exists.")

elif nav == "What-If Simulator":
    page_header("What-If Simulator", "Scenario analysis based on explicit assumptions, not a causal demand-response model.")
    c1, c2 = st.columns([1, 1])
    with c1:
        with st.container(border=True, key="scenario-input-card"):
            st.markdown("#### Scenario assumptions")
            baseline = st.number_input("Baseline demand", min_value=0.0, value=100.0)
            demand_change = st.slider("Demand change (%)", -50, 100, 10)
            promotion = st.checkbox("Promotion scenario")
            supply_delay = st.slider("Supply delay (days)", 0, 30, 0)
            inventory_adjustment = st.number_input("Inventory adjustment", value=0)
            price_change = st.slider("Price change (%)", -50, 100, 0)
            discount = st.slider("Discount (%)", 0, 80, 0)
            lead_time_change = st.slider("Lead-time change (days)", -30, 60, 0)
    with c2:
        with st.container(border=True, key="scenario-results-card"):
            st.markdown("#### Scenario results")
            scenario = api("POST", "/what-if", json={
                "baseline_demand": baseline,
                "demand_change_percent": demand_change,
                "promotion": promotion,
                "price_change_percent": price_change,
                "discount_percent": discount,
                "supply_delay_days": supply_delay,
                "inventory_adjustment": inventory_adjustment,
                "lead_time_change_days": lead_time_change,
            }) or {}
            simulated = scenario.get("simulated_demand", 0)
            gap = scenario.get("inventory_gap", 0)
            kpi("↗", "Simulated demand", f"{simulated:,.1f}", "Scenario assumption")
            kpi("!", "Inventory gap", f"{gap:,.1f}", "Demand less adjusted inventory")
            kpi("⏱", "Supply delay", f"{supply_delay} days", "Operational assumption")
            st.caption("No price-response model is trained. Promotion and demand changes are user assumptions.")

elif nav == "Alerts":
    page_header("Alerts & Notifications", "Current operational risks calculated from inventory and sales.")
    with st.container(border=True, key="alerts-list-card"):
        recommendations = api("GET", "/inventory/recommendations") or []
        filter_type = st.radio(
            "Alert type",
            ["All", "Critical", "Low Stock", "Overstock"],
            horizontal=True,
        )
        if recommendations:
            filtered = []
            for row in recommendations:
                status = "Critical" if row["status"] == "Stockout risk" and row["current_stock"] <= 0 else (
                    "Low Stock" if row["status"] == "Stockout risk" else (
                        "Overstock" if row["status"] == "Overstock risk" else None
                    )
                )
                if status and (filter_type == "All" or filter_type == status):
                    filtered.append({**row, "alert_type": status})
            if filtered:
                st.dataframe(pd.DataFrame(filtered), use_container_width=True, hide_index=True)
            else:
                st.success("No alerts match the selected filter.")
        else:
            st.info("No inventory records are available.")

elif nav == "Reports":
    page_header("Reports & Exports", "Download current database-backed reports.")
    reports = {
        "Forecast history": api("GET", "/reports/forecast") or [],
        "Inventory recommendations": api("GET", "/inventory/recommendations") or [],
        "Sales history": api("GET", "/sales") or [],
        "Model comparison": api("GET", "/reports/model-comparison") or [],
        "Sales analysis": api("GET", "/reports/sales") or [],
    }
    for name, rows in reports.items():
        with st.expander(name, expanded=True):
            if rows:
                df = pd.DataFrame(rows)
                st.dataframe(df, use_container_width=True, hide_index=True)
                st.download_button(
                    f"Download {name}",
                    df.to_csv(index=False).encode("utf-8"),
                    f"{name.lower().replace(' ', '_')}.csv",
                    "text/csv",
                    use_container_width=True,
                )
            else:
                st.info("No data is available for this report.")

elif nav == "Model Monitoring":
    page_header("Model Monitoring", "Transparent model and service availability.")
    health = api("GET", "/health")
    monitoring = api("GET", "/monitoring") or {}
    c1, c2, c3 = st.columns(3)
    c1.metric("API status", "Available" if health else "Unavailable")
    c2.metric("Moving Average", "Implemented")
    c3.metric("Naive / Seasonal Naive", "Implemented")
    with st.container(border=True, key="model-availability-card"):
        st.markdown("#### Model availability")
        availability = pd.DataFrame([
            {"Model": "Moving Average", "Status": "Implemented", "Evidence": "Live backend forecast endpoint"},
            {"Model": "Naive", "Status": "Implemented", "Evidence": "Live backend forecast endpoint"},
            {"Model": "Seasonal Naive", "Status": "Implemented", "Evidence": "Live backend forecast endpoint"},
            {"Model": "Random Forest", "Status": "Implemented", "Evidence": "Chronological training and joblib artifact"},
            {"Model": "XGBoost", "Status": "Implemented", "Evidence": "Chronological training and joblib artifact"},
            {"Model": "ARIMA", "Status": "Implemented", "Evidence": "Statsmodels training and artifact"},
            {"Model": "SARIMA", "Status": "Implemented", "Evidence": "Statsmodels training and artifact"},
            {"Model": "TFT", "Status": "Not implemented", "Evidence": "Deferred until architecture and dependencies are supported"},
        ])
        st.dataframe(availability, use_container_width=True, hide_index=True)
    training_history = monitoring.get("training_history", [])
    if training_history:
        st.markdown("#### Training history")
        st.dataframe(pd.DataFrame(training_history), use_container_width=True, hide_index=True)
    drift = monitoring.get("demand_drift")
    if drift:
        st.markdown("#### Demand distribution drift")
        st.json(drift)
    else:
        st.info("No drift indicator is reported because insufficient chronological history is available.")

elif nav == "Settings":
    page_header("Settings", "Workspace and API configuration.")
    with st.container(border=True, key="settings-profile-card"):
        st.markdown("#### Workspace profile")
        st.text_input("API endpoint", value=API_URL, disabled=True)
        st.text_input("Authenticated user", value=st.session_state.user.get("email", ""), disabled=True)
        st.text_input("Role", value=st.session_state.user.get("role", "").title(), disabled=True)
