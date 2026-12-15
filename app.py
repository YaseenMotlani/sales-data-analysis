from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# Smart Stock Intelligence & Expiry Risk Analyzer
# Put this file in the project root beside processed_data/
# ============================================================

st.set_page_config(
    page_title="Smart Stock Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "processed_data"

# -------------------- Visual theme --------------------
st.markdown("""
<style>
:root {
    --page: #0b1220;
    --panel: #131f33;
    --panel2: #192942;
    --border: #2a3b55;
    --muted: #a9b8cc;
    --accent: #62b6ff;
}
.stApp { background: var(--page); color: #edf4ff; }
[data-testid="stHeader"] { background: rgba(11,18,32,.92); }
[data-testid="stSidebar"] { background: #101b2e; border-right: 1px solid #263750; }
.block-container { padding-top: 2rem; padding-bottom: 2rem; max-width: 1500px; }
h1, h2, h3 { color: #f4f7fc !important; letter-spacing: -.02em; }
p, label, span { color: inherit; }
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1b2c47, #142239);
    border: 1px solid #304765;
    border-radius: 15px;
    padding: 17px 18px;
    box-shadow: 0 5px 18px rgba(0,0,0,.16);
}
[data-testid="stMetricLabel"] { color: #b8c9df !important; }
[data-testid="stMetricValue"] { color: #ffffff !important; }
[data-testid="stPlotlyChart"] {
    background: #111e32;
    border: 1px solid #263a56;
    border-radius: 15px;
    padding: 8px;
}
div[data-testid="stSelectbox"] > label,
div[data-testid="stDateInput"] > label { color: #dce8f8; font-weight: 600; }
div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #17263d; border-color: #344b69; border-radius: 9px;
}
[data-testid="stDataFrame"] { border: 1px solid #293d59; border-radius: 12px; }
.hero {
    padding: 22px 25px; border-radius: 18px; margin-bottom: 18px;
    background: linear-gradient(115deg, #18395b 0%, #172b49 52%, #202849 100%);
    border: 1px solid #365579;
}
.hero h1 { margin: 0; font-size: 2rem; }
.hero p { color: #c5d8ef; margin: 7px 0 0 0; }
.section-note { color: #a9bad0; font-size: .9rem; }
div.stButton > button { border-radius: 9px; }
hr { border-color: #2a3b55; }
</style>
""", unsafe_allow_html=True)

# -------------------- Data loading --------------------
@st.cache_data(show_spinner="Loading project datasets...")
def read_parquet(file_path):
    return pd.read_parquet(file_path)

def locate_file(names):
    for name in names:
        p = DATA_DIR / name
        if p.exists():
            return p
    return None

def load_data(names, label):
    p = locate_file(names)
    if p is None:
        st.error(
            f"{label} file not found. Expected {names} inside "
            f"`{DATA_DIR.as_posix()}`."
        )
        st.stop()
    try:
        return read_parquet(str(p)), p.name
    except Exception as e:
        st.error(f"Unable to read {p.name}: {e}")
        st.stop()

sales, sales_file = load_data(
    ["sales_clean.parquet", "sales_cleaned.parquet"], "Cleaned sales"
)
inventory, inventory_file = load_data(
    ["inventory_clean.parquet", "inventory_cleaned.parquet"], "Cleaned inventory"
)

def detect_col(df, candidates):
    # Match case-insensitively and ignore spaces, underscores, and punctuation.
    def norm(x):
        return "".join(ch for ch in str(x).lower() if ch.isalnum())
    lookup = {norm(c): c for c in df.columns}
    for candidate in candidates:
        key = norm(candidate)
        if key in lookup:
            return lookup[key]
    return None

# Sales fields: include the actual source naming variants seen in this project.
DATE = detect_col(sales, ["Transaction Date", "Date", "Sales Date", "Order Date"])
AMOUNT = detect_col(sales, ["Sales Amount", "Revenue", "Net Sales", "Sales"])
COGS = detect_col(sales, ["Cogs", "COGS", "Cost of Goods Sold"])
RETURN = detect_col(sales, ["Is Return", "Return Flag", "Is_Return"])
QTY = detect_col(sales, ["Quantity", "Qty", "Qty Sold", "Quantity Sold", "Units Sold"])
CATEGORY = detect_col(sales, ["Product Category", "Category", "Product Division"])
PRODUCT = detect_col(sales, [
    "Product Description", "Product Name", "Product No",
    "Product Number", "Product ID", "SKU", "Item"
])
CHANNEL = detect_col(sales, ["Sales Channel", "Channel"])
STORE = detect_col(sales, ["Store", "Store Name", "Store ID", "Store No"])

INV_QTY = detect_col(inventory, ["Qty on hand", "Quantity on hand", "Stock Quantity", "Qty"])
INV_COST = detect_col(inventory, ["Cost of Stocks", "Stock Cost", "Inventory Cost"])
INV_VALUE = detect_col(inventory, ["Stocks Selling Amount", "Stock Selling Amount", "Stock Value"])
INV_STATUS = detect_col(inventory, ["Stock Status", "Status", "Price Status", "Markdown Status"])

# Standardize numeric/date types without modifying the source files.
if DATE:
    sales[DATE] = pd.to_datetime(sales[DATE], errors="coerce")
for col in [AMOUNT, COGS, QTY, RETURN]:
    if col:
        sales[col] = pd.to_numeric(sales[col], errors="coerce")
for col in [INV_QTY, INV_COST, INV_VALUE]:
    if col:
        inventory[col] = pd.to_numeric(inventory[col], errors="coerce")

# -------------------- Common helpers --------------------
def money(x):
    return f"₹{x:,.0f}"

def revenue(df):
    return float(df[AMOUNT].fillna(0).sum()) if AMOUNT else 0.0

def cogs(df):
    return float(df[COGS].fillna(0).sum()) if COGS else 0.0

def gp(df):
    return revenue(df) - cogs(df)

def chart(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=25, r=25, t=55, b=35),
        font=dict(family="Arial", color="#eaf2ff", size=12),
        title=dict(font=dict(size=17, color="#f2f6ff")),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hoverlabel=dict(bgcolor="#17263d", font_color="#ffffff"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(150,175,210,.13)", zeroline=False)
    return fig

def header(title, subtitle):
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )

def kpis(df):
    r = revenue(df)
    cost = cogs(df)
    profit = r - cost
    margin = profit / r * 100 if r else 0
    cols = st.columns(4)
    cols[0].metric("Total Revenue", money(r))
    cols[1].metric("Estimated Gross Profit", money(profit))
    cols[2].metric("Gross Profit Margin", f"{margin:.2f}%")
    cols[3].metric("Sales Records", f"{len(df):,}")

def aggregate_top(df, group_col, value_col, n=10):
    result = df.groupby(group_col, dropna=False)[value_col].sum().reset_index()
    result[group_col] = result[group_col].fillna("Unknown").astype(str)
    return result.nlargest(n, value_col).sort_values(value_col)

def monthly_sales(df):
    if not DATE or not AMOUNT or df.empty:
        return None
    temp = df.dropna(subset=[DATE]).copy()
    if temp.empty:
        return None
    temp["Month"] = temp[DATE].dt.to_period("M").dt.to_timestamp()
    return temp.groupby("Month", as_index=False)[AMOUNT].sum().sort_values("Month")

# -------------------- Sidebar / filters --------------------
st.sidebar.markdown("## 🛒 Smart Stock")
st.sidebar.caption("Retail Sales  •  Inventory  •  Business Intelligence")
page = st.sidebar.radio(
    "DASHBOARD PAGES",
    [
        "Executive Overview",
        "Sales Analysis",
        "Product Performance",
        "Returns Analysis",
        "Inventory Analysis",
        "Business Insights",
    ],
)
st.sidebar.divider()
st.sidebar.markdown("### Filter the sales data")
st.sidebar.caption("Choose All to include every value. Filters update sales charts and KPIs.")

filtered = sales.copy()

if DATE and sales[DATE].notna().any():
    dmin, dmax = sales[DATE].min().date(), sales[DATE].max().date()
    date_range = st.sidebar.date_input(
        "Transaction date",
        value=(dmin, dmax),
        min_value=dmin,
        max_value=dmax,
        key="date_filter",
    )
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start, end = date_range
        filtered = filtered[filtered[DATE].dt.date.between(start, end)]

def apply_single_filter(df, col, label, key):
    if not col:
        return df
    values = sorted(df[col].dropna().astype(str).unique().tolist())
    choice = st.sidebar.selectbox(label, ["All"] + values, index=0, key=key)
    if choice != "All":
        df = df[df[col].astype(str) == choice]
    return df

filtered = apply_single_filter(filtered, CATEGORY, "Product category", "category_filter")
filtered = apply_single_filter(filtered, CHANNEL, "Sales channel", "channel_filter")
filtered = apply_single_filter(filtered, STORE, "Store", "store_filter")

if RETURN:
    filtered_normal = filtered[filtered[RETURN].fillna(0).eq(0)].copy()
    filtered_returns = filtered[filtered[RETURN].fillna(0).eq(1)].copy()
else:
    filtered_normal = filtered.copy()
    filtered_returns = filtered.iloc[0:0].copy()

# -------------------- Page: Executive Overview --------------------
if page == "Executive Overview":
    header("Smart Stock Intelligence", "Retail Sales • Inventory Analytics • Business Performance")
    st.markdown(
        f'<p class="section-note">Source: {sales_file} and {inventory_file} '
        f'&nbsp; | &nbsp; Showing {len(filtered_normal):,} normal sales records after filters</p>',
        unsafe_allow_html=True,
    )
    kpis(filtered_normal)

    left, right = st.columns([1.65, 1])
    with left:
        st.subheader("Monthly Revenue Trend")
        m = monthly_sales(filtered_normal)
        if m is not None:
            fig = px.line(m, x="Month", y=AMOUNT, markers=True)
            fig.update_traces(line=dict(width=3, color="#62b6ff"), marker=dict(size=7))
            st.plotly_chart(chart(fig, 390), use_container_width=True)
        else:
            st.info("Date and Sales Amount columns are needed for this chart.")
    with right:
        st.subheader("Top 10 Categories by Revenue")
        if CATEGORY and AMOUNT and not filtered_normal.empty:
            top_cat = aggregate_top(filtered_normal, CATEGORY, AMOUNT, 10)
            fig = px.bar(
                top_cat, x=AMOUNT, y=CATEGORY, orientation="h",
                text_auto=".2s", color=AMOUNT, color_continuous_scale="Blues",
            )
            fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Revenue (₹)")
            st.plotly_chart(chart(fig, 390), use_container_width=True)
        else:
            st.info("Category and Sales Amount fields are needed.")

    a, b = st.columns(2)
    with a:
        st.subheader("Top 10 Products by Revenue")
        if PRODUCT and AMOUNT and not filtered_normal.empty:
            top_prod = aggregate_top(filtered_normal, PRODUCT, AMOUNT, 10)
            fig = px.bar(top_prod, x=AMOUNT, y=PRODUCT, orientation="h", text_auto=".2s")
            fig.update_layout(yaxis_title="", xaxis_title="Revenue (₹)")
            st.plotly_chart(chart(fig, 430), use_container_width=True)
        else:
            st.warning("Product field was not detected. Check the source column names.")
    with b:
        st.subheader("Inventory Quantity by Stock Status")
        if INV_STATUS and INV_QTY:
            inv = inventory.groupby(INV_STATUS, as_index=False)[INV_QTY].sum()
            fig = px.bar(inv, x=INV_STATUS, y=INV_QTY, color=INV_STATUS, text_auto=".2s")
            fig.update_layout(xaxis_title="", yaxis_title="Quantity on hand", showlegend=False)
            st.plotly_chart(chart(fig, 430), use_container_width=True)
        elif INV_QTY:
            st.metric("Total on-hand quantity", f"{inventory[INV_QTY].sum():,.0f}")
        else:
            st.info("Inventory quantity/status fields were not detected.")

# -------------------- Page: Sales Analysis --------------------
elif page == "Sales Analysis":
    header("Sales Analysis", "Understand revenue trends and category contribution")
    kpis(filtered_normal)
    m = monthly_sales(filtered_normal)
    if m is not None:
        st.subheader("Monthly Revenue Trend")
        fig = px.line(m, x="Month", y=AMOUNT, markers=True)
        fig.update_traces(line=dict(width=3, color="#62b6ff"), marker=dict(size=7))
        st.plotly_chart(chart(fig, 390), use_container_width=True)

    if CATEGORY and AMOUNT and not filtered_normal.empty:
        left, right = st.columns(2)
        with left:
            st.subheader("Top 10 Categories by Revenue")
            cat = aggregate_top(filtered_normal, CATEGORY, AMOUNT, 10)
            fig = px.bar(cat, x=AMOUNT, y=CATEGORY, orientation="h", text_auto=".2s")
            fig.update_layout(yaxis_title="", xaxis_title="Revenue (₹)")
            st.plotly_chart(chart(fig, 430), use_container_width=True)
        with right:
            st.subheader("Top 10 Categories by Estimated Gross Profit")
            if COGS:
                temp = filtered_normal.groupby(CATEGORY).agg(
                    Revenue=(AMOUNT, "sum"), COGS=(COGS, "sum")
                ).reset_index()
                temp["Estimated Gross Profit"] = temp["Revenue"] - temp["COGS"]
                top_gp = temp.nlargest(10, "Estimated Gross Profit").sort_values("Estimated Gross Profit")
                fig = px.bar(top_gp, x="Estimated Gross Profit", y=CATEGORY,
                             orientation="h", text_auto=".2s")
                fig.update_layout(yaxis_title="", xaxis_title="Estimated gross profit (₹)")
                st.plotly_chart(chart(fig, 430), use_container_width=True)
            else:
                st.info("COGS field is required for estimated gross profit.")
        st.subheader("Category Performance")
        table = filtered_normal.groupby(CATEGORY).agg(
            Sales_Records=(AMOUNT, "size"),
            Revenue=(AMOUNT, "sum"),
        ).reset_index().sort_values("Revenue", ascending=False)
        if COGS:
            cost_table = filtered_normal.groupby(CATEGORY)[COGS].sum().reset_index()
            table = table.merge(cost_table, on=CATEGORY)
            table["Estimated Gross Profit"] = table["Revenue"] - table[COGS]
            table["Gross Profit Margin %"] = np.where(
                table["Revenue"].ne(0),
                table["Estimated Gross Profit"] / table["Revenue"] * 100, 0
            )
        st.dataframe(table, use_container_width=True, hide_index=True)
    else:
        st.warning("Category or Sales Amount column could not be detected.")

# -------------------- Page: Product Performance --------------------
elif page == "Product Performance":
    header("Product Performance", "Find best-selling products by revenue and units sold")
    if PRODUCT and AMOUNT and not filtered_normal.empty:
        agg = {AMOUNT: "sum"}
        if QTY:
            agg[QTY] = "sum"
        if COGS:
            agg[COGS] = "sum"
        prod = filtered_normal.groupby(PRODUCT, dropna=False).agg(agg).reset_index()
        prod[PRODUCT] = prod[PRODUCT].fillna("Unknown").astype(str)
        prod = prod.rename(columns={AMOUNT: "Revenue"})
        if QTY:
            prod = prod.rename(columns={QTY: "Quantity Sold"})
        if COGS:
            prod["Estimated Gross Profit"] = prod["Revenue"] - prod[COGS]

        c1, c2, c3 = st.columns(3)
        c1.metric("Products in filtered data", f"{prod[PRODUCT].nunique():,}")
        c2.metric("Top Product Revenue", money(prod["Revenue"].max()))
        if QTY:
            c3.metric("Total Units Sold", f"{prod['Quantity Sold'].sum():,.0f}")
        else:
            c3.metric("Product Records", f"{len(prod):,}")

        left, right = st.columns(2)
        with left:
            st.subheader("Top 10 Products by Revenue")
            top_rev = prod.nlargest(10, "Revenue").sort_values("Revenue")
            fig = px.bar(top_rev, x="Revenue", y=PRODUCT, orientation="h", text_auto=".2s")
            fig.update_layout(yaxis_title="", xaxis_title="Revenue (₹)")
            st.plotly_chart(chart(fig, 450), use_container_width=True)
        with right:
            if QTY:
                st.subheader("Top 10 Products by Quantity Sold")
                top_qty = prod.nlargest(10, "Quantity Sold").sort_values("Quantity Sold")
                fig = px.bar(top_qty, x="Quantity Sold", y=PRODUCT, orientation="h", text_auto=".2s")
                fig.update_layout(yaxis_title="", xaxis_title="Units sold")
                st.plotly_chart(chart(fig, 450), use_container_width=True)
            else:
                st.info("Quantity field was not detected.")
        if QTY:
            st.subheader("Product Revenue vs Quantity Sold")
            fig = px.scatter(
                prod, x="Quantity Sold", y="Revenue", hover_name=PRODUCT,
                size="Revenue", color="Revenue", color_continuous_scale="Blues",
            )
            st.plotly_chart(chart(fig, 430), use_container_width=True)
        st.subheader("Product Performance Details")
        st.dataframe(prod.sort_values("Revenue", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.error(
            "Product or Sales Amount field is missing. "
            f"Detected product column: {PRODUCT!r}; sales amount column: {AMOUNT!r}. "
            "The app checks Product Description, Product No, Product Name and Product ID."
        )
        with st.expander("Show detected source columns"):
            st.write(sales.columns.tolist())

# -------------------- Page: Returns Analysis --------------------
elif page == "Returns Analysis":
    header("Returns Analysis", "Measure return-marked sales records and their financial impact")
    if RETURN:
        total = len(filtered)
        n_returns = len(filtered_returns)
        rate = n_returns / total * 100 if total else 0
        a, b, c = st.columns(3)
        a.metric("Return-marked Records", f"{n_returns:,}")
        b.metric("Return Record Rate", f"{rate:.2f}%")
        c.metric("Return Amount", money(revenue(filtered_returns)))
        st.caption("This is a record-based return rate, not a unique order or customer return rate.")
        if DATE and AMOUNT and not filtered_returns.empty:
            mr = monthly_sales(filtered_returns)
            if mr is not None:
                st.subheader("Monthly Return Amount")
                fig = px.bar(mr, x="Month", y=AMOUNT, text_auto=".2s")
                st.plotly_chart(chart(fig, 380), use_container_width=True)
        st.subheader("Return Records (sample)")
        st.dataframe(filtered_returns.head(300), use_container_width=True, hide_index=True)
    else:
        st.warning("Return flag column was not detected.")
    st.info("Reason of Return was empty in the source dataset; reason-wise analysis is unavailable.")

# -------------------- Page: Inventory Analysis --------------------
elif page == "Inventory Analysis":
    header("Inventory Analysis", "Review stock quantities, valuation and inventory data quality")
    if INV_QTY:
        a, b, c = st.columns(3)
        a.metric("Total On-hand Quantity", f"{inventory[INV_QTY].fillna(0).sum():,.0f}")
        b.metric("Negative Quantity Records", f"{(inventory[INV_QTY] < 0).sum():,}")
        if INV_COST:
            c.metric("Total Stock Cost", money(inventory[INV_COST].fillna(0).sum()))
        else:
            c.metric("Inventory Records", f"{len(inventory):,}")
    if INV_STATUS and INV_QTY:
        st.subheader("Inventory Quantity by Stock Status")
        status = inventory.groupby(INV_STATUS, as_index=False)[INV_QTY].sum()
        fig = px.bar(status, x=INV_STATUS, y=INV_QTY, color=INV_STATUS, text_auto=".2s")
        fig.update_layout(xaxis_title="", yaxis_title="Quantity on hand")
        st.plotly_chart(chart(fig, 410), use_container_width=True)
    if INV_STATUS:
        st.subheader("Inventory Data Issues by Stock Status")
        temp = inventory.copy()
        temp["Negative Quantity Records"] = (temp[INV_QTY] < 0) if INV_QTY else False
        temp["Negative Cost Records"] = (temp[INV_COST] < 0) if INV_COST else False
        issue = temp.groupby(INV_STATUS)[
            ["Negative Quantity Records", "Negative Cost Records"]
        ].sum().reset_index()
        long = issue.melt(id_vars=INV_STATUS, var_name="Issue", value_name="Records")
        fig = px.bar(long, x=INV_STATUS, y="Records", color="Issue", barmode="group", text_auto=".2s")
        fig.update_layout(xaxis_title="", yaxis_title="Number of records")
        st.plotly_chart(chart(fig, 410), use_container_width=True)
    if INV_VALUE and INV_COST:
        st.subheader("Stock Selling Value vs Stock Cost")
        fig = px.scatter(inventory, x=INV_COST, y=INV_VALUE,
                         color=INV_STATUS if INV_STATUS else None, opacity=.55)
        st.plotly_chart(chart(fig, 410), use_container_width=True)
    st.caption("Expiry risk cannot be confirmed because batch-level expiry dates are not available in this dataset.")
    with st.expander("Preview inventory records"):
        st.dataframe(inventory.head(300), use_container_width=True, hide_index=True)

# -------------------- Page: Business Insights --------------------
elif page == "Business Insights":
    header("Business Insights & Recommendations", "Business actions supported by the available dataset")
    r, p = revenue(filtered_normal), gp(filtered_normal)
    margin = p / r * 100 if r else 0
    a, b, c = st.columns(3)
    a.metric("Filtered Revenue", money(r))
    b.metric("Estimated Gross Profit", money(p))
    c.metric("Estimated Gross Profit Margin", f"{margin:.2f}%")

    insights = [
        ("1. Revenue and category strategy",
         "Prioritize categories with strong revenue and estimated gross profit. Review low-performing categories before increasing inventory allocation."),
        ("2. Product-level planning",
         "Use top products by revenue and units sold to support assortment, replenishment and promotion decisions."),
        ("3. Return management",
         "Track return-marked records and capture standardized return reasons in future source data to identify root causes."),
        ("4. Inventory data accuracy",
         "Investigate negative stock quantities and negative stock costs before relying on the records for replenishment decisions."),
        ("5. Expiry monitoring",
         "Capture batch number and expiry date fields. The current dataset does not contain enough information to calculate actual expiry risk."),
    ]
    for title, body in insights:
        st.markdown(
            f'<div style="background:#14243b;border:1px solid #2b4565;'
            f'border-left:4px solid #62b6ff;border-radius:12px;'
            f'padding:15px 18px;margin:10px 0;">'
            f'<b style="color:#f4f7ff">{title}</b><br>'
            f'<span style="color:#c0cee0">{body}</span></div>',
            unsafe_allow_html=True,
        )
    st.caption("Recommendations are analytical suggestions; business improvements have not been measured.")

# -------------------- Footer --------------------
st.divider()
st.caption(
    "Smart Stock Intelligence & Expiry Risk Analyzer  |  "
    "Python • Pandas • Plotly • Streamlit  |  "
    "Estimated gross profit = revenue − COGS; it is not net profit."
)
