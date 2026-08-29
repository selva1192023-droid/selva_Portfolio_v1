"""
Sales Analytics Dashboard V2
============================
A beginner-friendly, professional Streamlit dashboard that analyses a
sales CSV file (or the bundled sample) and reports revenue, orders,
products, categories, regions, customers, payments and business insights.

Run:  streamlit run app.py
"""

import io
import os

import matplotlib

matplotlib.use("Agg")  # non-interactive backend (safe for Streamlit)

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Constants & global theme
# ---------------------------------------------------------------------------
SAMPLE_FILE = os.path.join(os.path.dirname(__file__), "sales_data.csv")
LOGO_FILE = os.path.join(os.path.dirname(__file__), "assets", "logo.png")

REQUIRED_COLUMNS = ["Order_ID", "Date", "Product", "Category", "Quantity"]
ALLOWED_COLUMNS = [
    "Order_ID", "Date", "Product", "Category", "Quantity",
    "Unit_Price", "Revenue", "Region", "City", "Customer_Type",
    "Payment_Method",
]

# Canonical column names used for loose matching during import
CANONICAL_COLUMNS = [
    "Order_ID", "Date", "Product", "Category", "Quantity",
    "Unit_Price", "Revenue", "Region", "City", "Customer_Name",
    "Customer_Type", "Payment_Method",
]

PALETTE = ["#2E86DE", "#28B463", "#E67E22", "#8E44AD", "#34495E", "#C0392B"]
PRIMARY = "#1F5E8C"
ACCENT = "#E67E22"

# Matplotlib looks good with a light chart background regardless of the theme
plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#DDDDDD",
        "grid.color": "#E8E8E8",
        "grid.alpha": 0.6,
        "axes.grid": True,
        "axes.axisbelow": True,
        "font.family": "DejaVu Sans",
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
    }
)


# ---------------------------------------------------------------------------
# 1. Data loading
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_sample_data(path):
    """Load the bundled sample CSV (cached for speed)."""
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


def load_data(uploaded_file):
    """Return a raw DataFrame from the upload or the bundled sample."""
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.success(f"Loaded uploaded file: **{uploaded_file.name}**")
        except Exception as error:
            st.error(f"Could not read the uploaded file: {error}")
            st.stop()
    else:
        df = load_sample_data(SAMPLE_FILE)
        if df.empty:
            st.error(
                "Sample dataset not found. Make sure `sales_data.csv` exists "
                "beside app.py, or upload a CSV file."
            )
            st.stop()
    return df


# ---------------------------------------------------------------------------
# 2. Data cleaning / validation
# ---------------------------------------------------------------------------
def normalise_columns(df):
    """Map common column spellings (Order ID, Order_Id, ...) to canonical names."""
    def fold(name):
        return str(name).strip().lower().replace("_", " ").replace("-", "").replace(" ", "")

    rename = {}
    for col in df.columns:
        key = fold(col)
        for canonical in CANONICAL_COLUMNS:
            if key == fold(canonical):
                rename[col] = canonical
                break
    return df.rename(columns=rename)


def validate_columns(df):
    """Raise a friendly error if required columns are missing."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if not df.empty and not missing:
        return None
    if missing:
        return (
            "The file must contain these columns: "
            + ", ".join(REQUIRED_COLUMNS)
            + f".\nMissing: {', '.join(missing)}"
        )
    return None


def clean_data(df):
    """
    Clean the raw frame:
    - standardise column names / types
    - convert dates, coerce numbers, handle missing + duplicates
    - recompute Revenue from Quantity x Unit_Price when needed
    """
    df = df.copy()
    df = normalise_columns(df)

    if df.empty or not validate_columns(df):
        return df, None

    duplicate_count = int(df.duplicated().sum())
    invalid_count = 0

    # 1. Convert Date
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    bad_dates = int(df["Date"].isna().sum())
    df = df.dropna(subset=["Date"])
    invalid_count += bad_dates

    # 2. Coerce numeric columns; drop rows without a positive quantity
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    bad_quantity = int((df["Quantity"].isna()) | (df["Quantity"] <= 0)).sum()
    df = df.dropna(subset=["Quantity"])
    df = df[df["Quantity"] > 0]
    invalid_count += bad_quantity

    for col in ["Revenue", "Unit_Price"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 3. Recalculate Revenue if it is missing or corrupt
    if "Unit_Price" in df.columns:
        if "Revenue" not in df.columns:
            df["Revenue"] = df["Quantity"] * df["Unit_Price"]
        else:
            bad_revenue = df["Revenue"].isna() | (df["Revenue"] <= 0)
            df.loc[bad_revenue, "Revenue"] = (
                df.loc[bad_revenue, "Quantity"] * df.loc[bad_revenue, "Unit_Price"]
            )

    # 4. Handle missing / empty categorical fields
    for col in ("Product", "Category", "Region", "City", "Customer_Type", "Payment_Method"):
        if col in df.columns:
            df.loc[df[col].isna() | df[col].astype(str).str.strip().eq(""), col] = "Unknown"

    # 5. Remove remaining duplicate rows after normalisation
    df = df.drop_duplicates().reset_index(drop=True)

    missing_total = int(df.isna().sum().sum())
    quality = {
        "missing": missing_total,
        "duplicates": duplicate_count,
        "invalid": invalid_count,
        "valid": int(len(df)),
    }
    return df, quality


def display_data_quality(raw_rows, quality):
    """Render the small data-quality summary as KPI-ish columns."""
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Rows (raw)", f"{raw_rows:,}")
    c2.metric("Missing Values", f"{quality['missing']:,}")
    c3.metric("Duplicate Rows", f"{quality['duplicates']:,}")
    c4.metric("Valid Records", f"{quality['valid']:,}")


# ---------------------------------------------------------------------------
# 3. Filtering
# ---------------------------------------------------------------------------
def filter_dataframe(df, filters):
    """Apply all sidebar filters to the dataframe."""
    filtered = df.copy()

    if "start_date" in filters and filters["start_date"] is not None:
        filtered = filtered[filtered["Date"] >= pd.Timestamp(filters["start_date"])]
    if "end_date" in filters and filters["end_date"] is not None:
        filtered = filtered[filtered["Date"] <= pd.Timestamp(filters["end_date"])]

    for col, key in (
        ("Region", "regions"),
        ("Category", "categories"),
        ("Product", "products"),
        ("Customer_Type", "customer_types"),
        ("Payment_Method", "payment_methods"),
    ):
        selected = filters.get(key)
        if selected:
            filtered = filtered[filtered[col].isin(selected)]

    return filtered


def compute_previous_period(df, start_date, end_date):
    """Slice the data for the equal-length period right before the selection."""
    if start_date is None or end_date is None:
        return pd.DataFrame()
    span = (end_date - start_date).days + 1
    prev_start = start_date - pd.Timedelta(days=span)
    prev_end = start_date - pd.Timedelta(days=1)
    mask = (df["Date"] >= prev_start) & (df["Date"] <= prev_end)
    return df[mask]


def pct_change(current, previous):
    if previous is None or previous <= 0:
        return None
    return (current - previous) / previous * 100.0


# ---------------------------------------------------------------------------
# 4. KPI calculations
# ---------------------------------------------------------------------------
def calculate_kpis(df):
    """Calculate the four headline KPIs."""
    total_revenue = float(df["Revenue"].sum()) if not df.empty else 0.0
    total_orders = int(df["Order_ID"].nunique()) if not df.empty else 0
    total_quantity = int(df["Quantity"].sum()) if not df.empty else 0
    avg_order_value = total_revenue / total_orders if total_orders else 0.0
    return {
        "revenue": total_revenue,
        "orders": total_orders,
        "quantity": total_quantity,
        "aov": avg_order_value,
    }


# ---------------------------------------------------------------------------
# 5. Charts (all return a matplotlib figure, or None when there is no data)
# ---------------------------------------------------------------------------
def create_sales_trend(df):
    """Monthly revenue line chart."""
    if df.empty:
        return None, None, None

    monthly = (
        df.groupby(df["Date"].dt.to_period("M"))["Revenue"]
        .sum()
        .reset_index()
    )
    monthly.columns = ["Month", "Revenue"]
    monthly["MonthLabel"] = monthly["Month"].astype(str)

    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=100)
    ax.plot(monthly["MonthLabel"], monthly["Revenue"],
            marker="o", linewidth=2.4, color=PRIMARY, markersize=5)
    ax.fill_between(monthly["MonthLabel"], monthly["Revenue"], alpha=0.12, color=PRIMARY)
    ax.set_title("Monthly Revenue Trend", loc="left", pad=12)
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="x", visible=False)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)

    best = monthly.iloc[monthly["Revenue"].idxmax()]
    worst = monthly.iloc[monthly["Revenue"].idxmin()]
    ax.plot(best["MonthLabel"], best["Revenue"], marker="o", ms=9,
            markerfacecolor="#27AE60", markeredgecolor="white")
    ax.plot(worst["MonthLabel"], worst["Revenue"], marker="o", ms=9,
            markerfacecolor="#C0392B", markeredgecolor="white")
    ax.annotate(f"Best · {best['Revenue']:,.0f}",
                (best["MonthLabel"], best["Revenue"]),
                textcoords="offset points", xytext=(0, 10),
                ha="center", color="#1E8449", fontweight="bold", fontsize=9)
    ax.annotate(f"Worst · {worst['Revenue']:,.0f}",
                (worst["MonthLabel"], worst["Revenue"]),
                textcoords="offset points", xytext=(0, -18),
                ha="center", color="#A93226", fontweight="bold", fontsize=9)

    return fig, best, worst


def create_product_analysis(df):
    """Top 10 products by revenue (horizontal bar)."""
    top_products = (
        df.groupby("Product")["Revenue"].sum()
        .nlargest(10).sort_values())
    top_df = (
        df.groupby("Product")
        .agg(Revenue=("Revenue", "sum"),
             Quantity=("Quantity", "sum"),
             Orders=("Order_ID", "nunique"))
        .sort_values("Revenue", ascending=False)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=100)
    ax.barh(top_products.index, top_products.values,
            color=PALETTE[: len(top_products)])
    ax.set_title("Top 10 Products by Revenue", loc="left", pad=12)
    ax.set_xlabel("Revenue")
    ax.invert_yaxis()
    ax.grid(axis="y", linestyle="")
    for i, value in enumerate(top_products.values):
        ax.text(value * 1.01, i, f"{value:,.0f}", va="center", fontsize=9)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)

    best_product = top_products.index[-1] if not top_products.empty else None
    return fig, top_products, best_product


def find_worst_product(df):
    """Return the product with the lowest total revenue."""
    if df.empty:
        return None
    by_revenue = df.groupby("Product")["Revenue"].sum()
    return by_revenue.idxmin()


def create_category_analysis(df):
    """Category revenue bars + pie of contribution + summary table."""
    if df.empty:
        return None, None

    cat = (
        df.groupby("Category")
        .agg(Revenue=("Revenue", "sum"),
             Quantity=("Quantity", "sum"),
             Orders=("Order_ID", "nunique"))
        .sort_values("Revenue", ascending=False)
        .reset_index()
    )
    cat["Share %"] = (cat["Revenue"] / cat["Revenue"].sum() * 100).round(1)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=100)
    ax1.bar(cat["Category"], cat["Revenue"], color=PALETTE[: len(cat)])
    ax1.set_title("Category Revenue", loc="left", pad=10)
    ax1.set_ylabel("Revenue")
    ax1.tick_params(axis="x", rotation=20)
    ax1.grid(axis="x", linestyle="--")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for i, value in enumerate(cat["Revenue"]):
        ax1.text(i, value * 1.02, f"{value:,.0f}", ha="center", fontsize=9)
    ax1.set_ylim(0, cat["Revenue"].max() * 1.15)

    ax2.pie(cat["Revenue"], labels=cat["Category"], autopct="%.1f%%",
            colors=PALETTE[: len(cat)], startangle=90,
            wedgeprops={"edgecolor": "white", "linewidth": 1.5})
    ax2.set_title("Revenue Share by Category", loc="left", pad=10)
    return fig, cat


def create_regional_analysis(df):
    """Regional revenue/order/quantity + bar chart."""
    region = (
        df.groupby("Region")
        .agg(Revenue=("Revenue", "sum"),
             Orders=("Order_ID", "nunique"),
             Quantity=("Quantity", "sum"))
        .sort_values("Revenue", ascending=False)
        .reset_index()
    )
    fig, ax = plt.subplots(figsize=(10, 4.4), dpi=100)
    colors = [PRIMARY if v == region["Revenue"].max() else "#B0D4F1"
              for v in region["Revenue"]]
    ax.bar(region["Region"], region["Revenue"], color=colors)
    ax.set_title("Regional Sales Performance", loc="left", pad=12)
    ax.set_ylabel("Revenue")
    ax.set_ylim(0, region["Revenue"].max() * 1.15)
    ax.grid(axis="y", linestyle="--")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for i, value in enumerate(region["Revenue"]):
        ax.text(i, value * 1.02, f"{value:,.0f}", ha="center", fontsize=10)
    return fig, region


def create_customer_analysis(df):
    """Comparison of New vs Returning customers."""
    if df.empty:
        return None, None
    customer = (
        df.groupby("Customer_Type")
        .agg(Orders=("Order_ID", "nunique"),
             Revenue=("Revenue", "sum"),
             Quantity=("Quantity", "sum"))
        .reset_index()
    )
    customer["AOV"] = (customer["Revenue"] / customer["Orders"]).round(0)

    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=100)
    x = customer["Customer_Type"]
    ax.bar(x, customer["Revenue"], color=PALETTE[: len(x)], alpha=0.9)
    ax.set_title("Revenue by Customer Type", loc="left", pad=12)
    ax.set_ylabel("Revenue")
    ax.grid(axis="y", linestyle="--")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for i, value in enumerate(customer["Revenue"]):
        ax.text(i, value * 1.02, f"{value:,.0f}", ha="center", fontsize=10)
    return fig, customer


def create_payment_analysis(df):
    """Payment method usage: transactions, revenue, share."""
    if df.empty:
        return None, None
    payment = (
        df.groupby("Payment_Method")
        .agg(Transactions=("Order_ID", "count"),
             Revenue=("Revenue", "sum"))
        .reset_index()
    )
    payment["Share %"] = (payment["Transactions"] / payment["Transactions"].sum() * 100).round(1)
    payment = payment.sort_values("Transactions", ascending=False)

    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=100)
    ax.pie(payment["Transactions"], labels=payment["Payment_Method"],
           autopct="%.1f%%", colors=PALETTE[: len(payment)],
           startangle=90, wedgeprops={"edgecolor": "white", "linewidth": 1.5})
    ax.set_title("Payment Method Usage (by no. of transactions)", loc="left", pad=12)
    return fig, payment


# ---------------------------------------------------------------------------
# 6. Business insights & performance indicators
# ---------------------------------------------------------------------------
def generate_insights(df):
    """Create plain-English insights using Pandas logic only."""
    insights = []
    if df.empty:
        insights.append("No data to analyse for the current filters.")
        return insights

    # Best category & product
    best_category = (
        df.groupby("Category")["Revenue"].sum().idxmax()
    )
    best_product = df.groupby("Product")["Revenue"].sum().idxmax()
    best_region = df.groupby("Region")["Revenue"].sum().idxmax()
    highest_month = (
        df.groupby(df["Date"].dt.to_period("M"))["Revenue"].sum().idxmax()
    )
    lowest_month = (
        df.groupby(df["Date"].dt.to_period("M"))["Revenue"].sum().idxmin()
    )
    top_payment = df["Payment_Method"].value_counts().idxmax()
    top_customer_type = df["Customer_Type"].value_counts().idxmax()
    top_city = df.groupby("City")["Revenue"].sum().idxmax()
    avg_order = df["Revenue"].sum() / df["Order_ID"].nunique()

    # Monthly growth
    monthly = df.groupby(df["Date"].dt.to_period("M"))["Revenue"].sum()
    if len(monthly) >= 2:
        change = (monthly.iloc[-1] - monthly.iloc[-2]) / monthly.iloc[-2] * 100
        direction = "increased" if change >= 0 else "decreased"
        insights.append(
            f"In the latest month sales {direction} by **{abs(change):.1f}%** "
            f"compared to the previous month."
        )

    insights.extend([
        f"**{best_category}** generated the highest revenue (₹{df.groupby('Category')['Revenue'].sum().max():,.0f}).",
        f"**{best_region}** region recorded the highest sales (₹{df.groupby('Region')['Revenue'].sum().max():,.0f}).",
        f"**{highest_month}** was the strongest sales month "
        f"(₹{monthly.max():,.0f}), while **{lowest_month}** was the weakest.",
        f"**{best_product}** is the best-selling product by revenue.",
        f"**{top_payment}** is the most commonly used payment method "
        f"({df['Payment_Method'].value_counts().iloc[0]} transactions).",
        f"**{top_customer_type}** customers made the most orders.",
        f"**{top_city}** is the top-performing city by revenue.",
        f"Average order value is ₹{avg_order:,.0f}.",
    ])
    return insights


def compute_performance_indicators(df, prev_df):
    """Small set of labelled performance metrics."""
    cur = calculate_kpis(df)
    prev = calculate_kpis(prev_df) if not prev_df.empty else {k: None for k in cur}

    revenue_growth = pct_change(cur["revenue"], prev["revenue"])
    order_growth = pct_change(cur["orders"], prev["orders"]) if cur["orders"] else None

    indicators = [
        ("Revenue Growth", f"{revenue_growth:+.1f}%" if revenue_growth is not None else "n/a"),
        ("Order Growth", f"{order_growth:+.1f}%" if order_growth is not None else "n/a"),
        ("Average Order Value", f"₹{cur['aov']:,.0f}"),
        ("Avg Quantity per Order",
         f"{cur['quantity'] / cur['orders']:.2f}" if cur["orders"] else "n/a"),
    ]

    # Top contribution
    if not df.empty:
        top_product = df.groupby("Product")["Revenue"].sum()
        top_category = df.groupby("Category")["Revenue"].sum()
        indicators.append((
            f"Top Product Contribution ({top_product.idxmax()})",
            f"{top_product.max() / top_product.sum() * 100:.1f}%",
        ))
        indicators.append((
            f"Top Category Contribution ({top_category.idxmax()})",
            f"{top_category.max() / top_category.sum() * 100:.1f}%",
        ))
    return indicators


# ---------------------------------------------------------------------------
# 7. Downloads & summary
# ---------------------------------------------------------------------------
def to_csv(df):
    return df.to_csv(index=False).encode("utf-8")


def build_summary_report(df, kpis):
    """Build the printable summary report (metrics + key winners)."""
    if df.empty:
        return None
    top_product = df.groupby("Product")["Revenue"]
    top_category = df.groupby("Category")["Revenue"]
    top_region = df.groupby("Region")["Revenue"]
    summary = [
        ("Total Revenue", f"₹{kpis['revenue']:,.0f}"),
        ("Total Orders", f"{kpis['orders']:,}"),
        ("Total Quantity", f"{kpis['quantity']:,}"),
        ("Average Order Value", f"₹{kpis['aov']:,.0f}"),
        ("Top Product", f"{top_product.idxmax()} (₹{top_product.max():,.0f})"),
        ("Top Category", f"{top_category.idxmax()} (₹{top_category.max():,.0f})"),
        ("Top Region", f"{top_region.idxmax()} (₹{top_region.max():,.0f})"),
        ("Date Range", f"{df['Date'].min().date()} — {df['Date'].max().date()}"),
        ("Records (filtered)", f"{len(df):,}"),
    ]
    return pd.DataFrame(summary, columns=["Metric", "Value"])


# ---------------------------------------------------------------------------
# 8. UI helpers
# ---------------------------------------------------------------------------
def render_header():
    col_logo, col_text = st.columns([1, 5])
    with col_logo:
        if os.path.exists(LOGO_FILE):
            st.image(LOGO_FILE, width=70)
        else:
            st.markdown(":bar_chart:")
    with col_text:
        st.markdown(
            f"<h1 style='margin-bottom:0px;font-size:26px'>Sales Analytics "
            f"Dashboard</h1>",
            unsafe_allow_html=True,
        )
        st.caption("Interactive business intelligence for sales data · "
                   "Upload a CSV or explore the bundled sample dataset.")


def render_section_header(title, icon="📊"):
    st.markdown(
        f"<hr style='margin-top:18px;margin-bottom:8px;border-top:1px solid #E4E4E4;'/>"
        f"<h2 style='font-size:20px;margin-bottom:2px'>{icon} {title}</h2>",
        unsafe_allow_html=True,
    )


def format_inr(value):
    """Basic indian number formatting."""
    return f"₹{value:,.0f}"


# ---------------------------------------------------------------------------
# Main app
# ---------------------------------------------------------------------------
def main():
    st.set_page_config(
        page_title="Sales Analytics Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    render_header()

    # ---------- Sidebar ----------
    uploaded = st.sidebar.file_uploader(
        "Upload your sales CSV", type=["csv"], help="Columns: Order_ID, Date, Product, ..."
    )
    if st.sidebar.button("Reset filters"):
        st.session_state.pop("filters_cache", None)

    raw_df = load_data(uploaded)

    try:
        df, quality = clean_data(raw_df)
    except Exception:
        st.error("Uploaded file could not be processed. Please check the format.")
        st.stop()

    validation_error = validate_columns(df)
    if validation_error:
        st.error(validation_error)
        st.stop()

    if df.empty:
        st.warning("⚠️ No valid records found after cleaning. Please upload a CSV with valid data.")
        st.stop()

    show_data_quality = st.sidebar.checkbox("Show data-quality summary", value=False)
    if show_data_quality and quality:
        st.sidebar.markdown("##### Data Quality")
        st.sidebar.metric("Total Rows (raw)", f"{len(raw_df):,}")
        st.sidebar.metric("Missing Values", f"{quality['missing']:,}")
        st.sidebar.metric("Duplicate Rows", f"{quality['duplicates']:,}")
        st.sidebar.metric("Valid Records", f"{quality['valid']:,}")

    # Filter option lists derived from the *full* cleaned data
    all_regions = sorted(df["Region"].dropna().unique().tolist())
    all_categories = sorted(df["Category"].dropna().unique().tolist())
    all_products = sorted(df["Product"].dropna().unique().tolist())
    all_customer_types = sorted(df["Customer_Type"].dropna().unique().tolist())
    all_payments = sorted(df["Payment_Method"].dropna().unique().tolist())
    date_min, date_max = df["Date"].min().date(), df["Date"].max().date()

    st.sidebar.markdown("### Filters")
    st.sidebar.caption("All charts and KPIs below update automatically.")

    date_range = st.sidebar.date_input(
        "Date Range", value=(date_min, date_max),
        min_value=date_min, max_value=date_max,
    )

    filters = {
        "start_date": None, "end_date": None,
        "regions": st.sidebar.multiselect("Region", all_regions),
        "categories": st.sidebar.multiselect("Category", all_categories),
        "products": st.sidebar.multiselect("Product", all_products),
        "customer_types": st.sidebar.multiselect("Customer Type", all_customer_types),
        "payment_methods": st.sidebar.multiselect("Payment Method", all_payments),
    }
    if isinstance(date_range, tuple) or isinstance(date_range, list):
        if len(date_range) == 2:
            filters["start_date"], filters["end_date"] = date_range
    else:
        filters["start_date"] = filters["end_date"] = date_range

    # ---------- Apply filters ----------
    filtered_df = filter_dataframe(df, filters)
    previous_df = compute_previous_period(df, filters["start_date"], filters["end_date"])

    if filtered_df.empty:
        st.warning("⚠️ No data available for the selected filters. Adjust or clear some filters.")
        st.stop()

    kpis = calculate_kpis(filtered_df)
    prev_kpis = {}
    if not previous_df.empty:
        prev_kpis = calculate_kpis(previous_df)

    # ---------- Overview ----------
    render_section_header("Overview", "📊")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Revenue", format_inr(kpis["revenue"]),
              delta=fmt_delta(pct_change(kpis["revenue"], prev_kpis.get("revenue"))))
    c2.metric("Total Orders", f"{kpis['orders']:,}",
              delta=fmt_delta(pct_change(kpis["orders"], prev_kpis.get("orders"))))
    c3.metric("Total Quantity", f"{kpis['quantity']:,}",
              delta=fmt_delta(pct_change(kpis["quantity"], prev_kpis.get("quantity"))))
    c4.metric("Average Order Value", format_inr(kpis["aov"]))

    st.markdown("")
    trend_fig, best_month, worst_month = create_sales_trend(filtered_df)
    if trend_fig:
        st.pyplot(trend_fig)

    cL, cR = st.columns([2, 1])
    with cL:
        st.markdown("#### Sales Trend Snapshot")
        if best_month is not None:
            st.write(
                f"Highest sales month: **{best_month['MonthLabel']}** "
                f"({format_inr(best_month['Revenue'])})"
            )
            st.write(
                f"Lowest sales month: **{worst_month['MonthLabel']}** "
                f"({format_inr(worst_month['Revenue'])})"
            )
        perf = compute_performance_indicators(filtered_df, previous_df)
        for label, value in perf:
            st.markdown(f"- **{label}:** {value}")

    # ---------- Product ----------
    render_section_header("Product & Category Analysis", "🏆")
    prod_fig, top_products, best_product = create_product_analysis(filtered_df)
    if prod_fig:
        st.pyplot(prod_fig)
        c1, c2 = st.columns(2)
        c1.markdown(f"**Best-selling product:** `{best_product}`")
        c2.markdown(f"**Worst-performing product:** `{find_worst_product(filtered_df)}`")

    cat_fig, cat_df = create_category_analysis(filtered_df)
    if cat_fig:
        st.pyplot(cat_fig)
        with st.expander("View Category Summary Table"):
            st.dataframe(cat_df.style.format("{:,.0f}", subset=["Revenue", "Quantity"]),
                         use_container_width=True, hide_index=True)

    # ---------- Regional ----------
    render_section_header("Regional Analysis", "🗺️")
    region_fig, region_df = create_regional_analysis(filtered_df)
    if region_fig:
        st.pyplot(region_fig)
        c1, c2 = st.columns(2)
        c1.metric("Best Region", region_df.iloc[0]["Region"],
                  format_inr(region_df.iloc[0]["Revenue"]))
        c2.metric("Lowest-performing Region", region_df.iloc[-1]["Region"],
                  format_inr(region_df.iloc[-1]["Revenue"]))
        with st.expander("View Regional Table"):
            st.dataframe(region_df, use_container_width=True, hide_index=True)

    # ---------- Customer & Payment ----------
    render_section_header("Customer & Payment Analysis", "👥")
    cust_fig, cust_df = create_customer_analysis(filtered_df)
    if cust_fig:
        col_top = st.columns([1, 1])[0]
        st.pyplot(cust_fig)
        with st.expander("View Customer Table"):
            st.dataframe(cust_df, use_container_width=True, hide_index=True)

    pay_fig, pay_df = create_payment_analysis(filtered_df)
    if pay_fig:
        st.pyplot(pay_fig)
        with st.expander("View Payment Summary"):
            st.dataframe(pay_df, use_container_width=True, hide_index=True)

    # ---------- Insights ----------
    render_section_header("Automated Business Insights", "💡")
    insights = generate_insights(filtered_df)
    for tip in insights:
        st.markdown(f"- {tip}")

    # ---------- Detailed data ----------
    render_section_header("Detailed Sales Data", "📂")
    with st.expander("View filtered dataset", expanded=False):
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)
        download_cols = st.columns(2)
        download_cols[0].download_button(
            "⬇️ Download Filtered Data", to_csv(filtered_df),
            file_name="filtered_sales_data.csv", mime="text/csv",
        )
        summary = build_summary_report(filtered_df, kpis)
        download_cols[1].download_button(
            "📄 Download Summary Report", to_csv(summary),
            file_name="summary_report.csv", mime="text/csv",
        )
        st.caption("The filtered data is used everywhere in the report, so "
                   "downloads always match what is on screen.")

    st.caption("Built with Python, Pandas, Matplotlib & Streamlit · "
               "No external APIs required.")


def fmt_delta(value):
    if value is None:
        return "n/a"
    return f"{value:+.1f}%"


if __name__ == "__main__":
    main()