import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Olist E-Commerce Customer Analytics",
    page_icon="📊",
    layout="wide"
)

# 2. Load processed datasets with caching for fast performance
@st.cache_data
def load_data():
    df_rfm = pd.read_csv("data/processed/olist_rfm_segments.csv")
    df_cohort = pd.read_csv("data/processed/olist_cohort_retention.csv")
    df_tx = pd.read_csv("data/processed/olist_clean_transactions.csv")
    return df_rfm, df_cohort, df_tx

df_rfm, df_cohort, df_tx = load_data()

# 3. Title & Executive Summary
st.title("📊 E-Commerce Customer Segmentation & Retention Dashboard")
st.markdown(
    "Interactive RFM segmentation and cohort retention analysis based on **93,358 unique customers** "
    "from the Olist Brazilian E-Commerce dataset."
)

# 4. Sidebar Filters
st.sidebar.header("Filter Options")
all_segments = df_rfm["segment"].unique().tolist()
selected_segments = st.sidebar.multiselect(
    "Select Customer Segments:",
    options=all_segments,
    default=all_segments
)

# Filter RFM dataframe based on user selection
filtered_rfm = df_rfm[df_rfm["segment"].isin(selected_segments)]

# 5. Top KPI Cards
col1, col2, col3, col4 = st.columns(4)

total_customers = len(filtered_rfm)
total_revenue = filtered_rfm["monetary"].sum()
avg_monetary = filtered_rfm["monetary"].mean() if total_customers > 0 else 0
repeat_rate = (
    (filtered_rfm["frequency"] > 1).sum() / total_customers * 100
    if total_customers > 0 else 0
)

col1.metric("Total Customers", f"{total_customers:,}")
col2.metric("Total Revenue", f"R$ {total_revenue:,.2f}")
col3.metric("Avg. Spend / Customer", f"R$ {avg_monetary:,.2f}")
col4.metric("Repeat Purchase Rate", f"{repeat_rate:.2f}%")

st.divider()

# 6. Interactive Charts Section (2 Columns)
st.subheader("📈 Customer Segmentation & Revenue Contribution")
chart_col1, chart_col2, =st.columns(2)

# Prepare aggregated data per segment from filtered_rfm
seg_df = (
    filtered_rfm.groupby('segment').agg(
        customer_count=('customer_unique_id', 'count'),
        total_revenue=('monetary', 'sum'),
        avg_monetary=('monetary', 'mean')
    ).reset_index().sort_values('total_revenue', ascending=False)
)

with chart_col1:
    fig_cust = px.bar(
        seg_df,
        x='segment',
        y='customer_count',
        color='segment',
        text_auto=',',
        title="Customer Count by Segment",
        labels={"segment": "Customer Segment", "customer_count": "Number of Customers"}
    )
    fig_cust.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig_cust, use_container_width=True)

with chart_col2:
    fig_rev = px.bar(
        seg_df,
        x="segment",
        y="total_revenue",
        color="segment",
        text_auto=".2s",
        title="Total Revenue by Segment (R$)",
        labels={"segment": "Customer Segment", "total_revenue": "Total Revenue (R$)"}
    )
    fig_rev.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig_rev, use_container_width=True)

st.divider()

# 7. Cohort Retention Heatmap
st.subheader("🗓️ Monthly Cohort Retention Heatmap (2017 Cohorts)")
st.markdown("Percentage of first-time buyers returning in subsequent months (`Month 0` = 100%).")

# Filter 2017 cohorts and first 12 months (columns '0' to '11')
cohort_2017 = df_cohort[df_cohort["cohort_month"].between("2017-01", "2017-12")].set_index("cohort_month")
month_cols = [str(i) for i in range(12) if str(i) in cohort_2017.columns]
heatmap_data = cohort_2017[month_cols].round(2)

fig_heatmap = px.imshow(
    heatmap_data,
    text_auto=True,
    aspect="auto",
    color_continuous_scale="YlGnBu",
    zmin=0,
    zmax=1.0,
    labels=dict(x="Months Since First Purchase", y="Cohort Month", color="Retention (%)")
)
fig_heatmap.update_layout(height=480)
st.plotly_chart(fig_heatmap, use_container_width=True)

st.divider()

# 8. Top Product Categories & High-Value Customers (2 Columns)
st.subheader("🏆 Top Product Categories & Priority Customers")
bottom_col1, bottom_col2 = st.columns(2)

with bottom_col1:
    top_categories = (
        df_tx.groupby("category")["price"]
        .sum()
        .reset_index()
        .sort_values("price", ascending=False)
        .head(10)
    )
    fig_cat = px.bar(
        top_categories,
        x="price",
        y="category",
        orientation="h",
        text_auto=".2s",
        title="Top 10 Product Categories by Revenue (R$)",
        labels={"price": "Total Revenue (R$)", "category": "Category"}
    )
    fig_cat.update_layout(yaxis=dict(autorange="reversed"), height=420)
    st.plotly_chart(fig_cat, use_container_width=True)

with bottom_col2:
    st.markdown("**Top 10 Highest-Spending Customers (Filtered)**")
    top_customers = (
        filtered_rfm[["customer_unique_id", "segment", "recency", "frequency", "monetary"]]
        .sort_values("monetary", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    top_customers.columns = ["Customer ID", "Segment", "Recency (Days)", "Orders", "Total Spend (R$)"]
    st.dataframe(
        top_customers.style.format({"Total Spend (R$)": "R$ {:,.2f}"}),
        use_container_width=True,
        height=380
    )

# 9. Key Findings & Strategic Recommendations
st.divider()
st.subheader("💡 Key Findings & Business Recommendations")

rec_col1, rec_col2, rec_col3 = st.columns(3)

with rec_col1:
    st.success("**1. Convert Promising First-Timers**")
    st.markdown(
        "**48.5% of customers** (`New / Promising Buyers`) bought once recently. "
        "Trigger automated 2nd-purchase vouchers within 30 days of delivery before they churn."
    )

with rec_col2:
    st.warning("**2. Fix Month-1 Drop-Off**")
    st.markdown(
        "Cohort retention drops below **1%** immediately after Month 0 across all 2017 cohorts. "
        "Introduce post-purchase email/app reminders tailored to top categories like `health_beauty` and `watches_gifts`."
    )

with rec_col3:
    st.info("**3. VIP Loyalty Tier for Champions**")
    st.markdown(
        "Repeat buyers (`Champions` & `Loyal`) represent only **3.0%** of users but spend **>2x more** per customer "
        "(R$ 299.87 vs R$ 138.14). Protect them with exclusive perks and early-access deals."
    )