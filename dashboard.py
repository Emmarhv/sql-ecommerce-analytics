import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

# Set page config
st.set_page_config(page_title="Data Analytics Portfolio", layout="wide")

# Custom CSS to improve aesthetics
st.markdown("""
<style>
    .reportview-container {
        background: #F0F4F8;
    }
    .main-title {
        font-size: 3rem;
        color: #1E293B;
        font-weight: 800;
        text-align: center;
        margin-bottom: 0px;
    }
    .subtitle {
        font-size: 1.2rem;
        color: #475569;
        text-align: center;
        margin-bottom: 30px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">E-Commerce Data Warehouse Analytics</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">An Advanced SQL & Business Intelligence Portfolio Project</p>', unsafe_allow_html=True)

st.markdown("""
### Project Overview
This interactive portfolio project demonstrates advanced **SQL querying** and **Business Intelligence (BI)** visualization skills. 
The analysis connects to a local DuckDB relational database containing thousands of mock e-commerce transactions (Customers, Orders, Products, and Order Items). 

Through the use of **Window Functions**, **Common Table Expressions (CTEs)**, and **Complex Joins**, the project transforms raw, unstructured transactional data into highly actionable executive insights. 
""")

st.divider()

# Connect to database
@st.cache_resource
def get_connection():
    return duckdb.connect('ecommerce.duckdb', read_only=True)

con = get_connection()

# ==========================================
# 0. High-Level Global Metrics
# ==========================================
st.header("Executive Dashboard: Global Operations")
st.markdown("Before diving into complex queries, it is crucial to establish the baseline of the dataset.")

q_global = """
SELECT 
    COUNT(DISTINCT o.order_id) as total_orders,
    COUNT(DISTINCT c.customer_id) as total_customers,
    SUM(oi.quantity * oi.unit_price) as total_revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status = 'Completed';
"""
df_global = con.execute(q_global).df()

col1, col2, col3 = st.columns(3)
col1.metric("Total Completed Orders", f"{df_global['total_orders'].iloc[0]:,}")
col2.metric("Total Active Customers", f"{df_global['total_customers'].iloc[0]:,}")
col3.metric("Global Lifetime Revenue", f"€{df_global['total_revenue'].iloc[0]:,.2f}")

# Adding a visual pie chart for category distribution
q_categories = """
SELECT 
    p.category, 
    SUM(oi.quantity * oi.unit_price) as revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status = 'Completed'
GROUP BY p.category
"""
df_cat = con.execute(q_categories).df()
fig_cat = px.pie(df_cat, values='revenue', names='category', title="Revenue Distribution by Category", hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
st.plotly_chart(fig_cat, use_container_width=True)

st.divider()

# ==========================================
# 1. Month-over-Month Revenue Growth
# ==========================================
st.header("1. Financial Health: Month-over-Month (MoM) Growth")
st.markdown("""
**Analytical Objective:** To track the financial velocity of the company. It is necessary to determine if revenue is consistently growing month over month.  
**SQL Methodology:** The analysis utilizes SQL **Window Functions** (`LAG() OVER(ORDER BY...)`) to calculate the delta between the current row's revenue and the preceding row's revenue.
""")

q1 = """
WITH monthly_revenue AS (
    SELECT 
        DATE_TRUNC('month', o.order_date) AS order_month,
        SUM(oi.quantity * oi.unit_price) AS total_revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'Completed'
    GROUP BY DATE_TRUNC('month', o.order_date)
)
SELECT 
    order_month,
    total_revenue,
    LAG(total_revenue) OVER (ORDER BY order_month) AS prev_month_revenue,
    ROUND(
        ((total_revenue - LAG(total_revenue) OVER (ORDER BY order_month)) / 
        LAG(total_revenue) OVER (ORDER BY order_month)) * 100, 
    2) AS mom_growth_percentage
FROM monthly_revenue
ORDER BY order_month;
"""

try:
    df_mom = con.execute(q1).df()
    
    # FIX: Remove the first two rows to avoid the massive outlier caused by the first partial month of data generation
    df_plot = df_mom.iloc[2:].copy()
    
    avg_growth = df_plot['mom_growth_percentage'].mean()
    
    st.success(f"**Insight & Conclusion:** The data indicates an average monthly growth volatility of {avg_growth:.1f}%. The bar chart dynamically colors negative growth months in red, allowing stakeholders to easily pinpoint problematic seasons.")
    
    # Interactive visualization
    df_plot['Growth_Color'] = df_plot['mom_growth_percentage'].apply(lambda x: 'Positive' if x > 0 else 'Negative')
    fig1 = px.bar(df_plot.dropna(), x='order_month', y='mom_growth_percentage', color='Growth_Color',
                   color_discrete_map={'Positive': '#10B981', 'Negative': '#EF4444'},
                   title="Month-over-Month Growth Percentage (%)")
    fig1.update_yaxes(title="Growth (%)")
    fig1.update_xaxes(title="Month")
    st.plotly_chart(fig1, use_container_width=True)
except Exception as e:
    st.error(f"Error: {e}")

st.divider()

# ==========================================
# 2. Customer Cohort Retention
# ==========================================
st.header("2. Customer Loyalty: Cohort Retention Analysis")
st.markdown("""
**Analytical Objective:** To measure customer loyalty and churn. A "Cohort" is defined as a group of users who made their first purchase in the same month. The goal is to track how many users from each cohort return in subsequent months.  
**SQL Methodology:** The analysis relies on **Common Table Expressions (CTEs)**. The first CTE isolates the initial purchase date, while the second joins this data back to the main orders table to group subsequent activity by month offsets.
""")

q2 = """
WITH customer_first_purchase AS (
    SELECT 
        customer_id,
        MIN(DATE_TRUNC('month', order_date)) AS cohort_month
    FROM orders
    WHERE status = 'Completed'
    GROUP BY customer_id
),
cohort_activity AS (
    SELECT 
        cfp.cohort_month,
        DATE_TRUNC('month', o.order_date) AS activity_month,
        COUNT(DISTINCT o.customer_id) AS active_customers
    FROM orders o
    JOIN customer_first_purchase cfp ON o.customer_id = cfp.customer_id
    WHERE o.status = 'Completed'
    GROUP BY cfp.cohort_month, DATE_TRUNC('month', o.order_date)
)
SELECT 
    cohort_month,
    activity_month,
    EXTRACT(year FROM age(activity_month, cohort_month)) * 12 + 
    EXTRACT(month FROM age(activity_month, cohort_month)) AS month_index,
    active_customers
FROM cohort_activity
ORDER BY cohort_month, month_index;
"""

try:
    df_cohort = con.execute(q2).df()
    pivot_cohort = df_cohort.pivot(index='cohort_month', columns='month_index', values='active_customers')
    if pd.api.types.is_datetime64_any_dtype(pivot_cohort.index):
        pivot_cohort.index = pivot_cohort.index.strftime('%Y-%m')
        
    st.success("**Insight & Conclusion:** The diagonal decay in the heatmap below visually represents churn. The analysis suggests that targeted marketing campaigns should be deployed precisely in the months where the deepest color drops occur.")
    
    fig2 = px.imshow(pivot_cohort, text_auto=True, aspect="auto", 
                     color_continuous_scale='Teal',
                     labels=dict(x="Months Since First Purchase (Month 0 = Acquisition)", y="Acquisition Cohort", color="Active Users"))
    st.plotly_chart(fig2, use_container_width=True)
except Exception as e:
    st.error(f"Error: {e}")

st.divider()

# ==========================================
# 3. Product Profitability Ranking
# ==========================================
st.header("3. Inventory Strategy: True Profitability Ranking")
st.markdown("""
**Analytical Objective:** Gross revenue can be a deceptive metric if profit margins are thin. This query identifies the absolute best-selling products based purely on net profit contribution.  
**SQL Methodology:** The script joins three tables (Orders, Items, Products) and uses the `RANK() OVER (PARTITION BY category ORDER BY profit DESC)` analytical function to isolate top performers per category.
""")

q3 = """
WITH product_metrics AS (
    SELECT 
        p.category,
        p.product_name,
        SUM(oi.quantity) AS total_units_sold,
        SUM(oi.quantity * oi.unit_price) AS total_revenue,
        SUM(oi.quantity * (oi.unit_price - p.cost_price)) AS total_profit
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.status = 'Completed'
    GROUP BY p.category, p.product_name
)
SELECT 
    category,
    product_name,
    total_units_sold,
    total_revenue,
    total_profit,
    RANK() OVER (PARTITION BY category ORDER BY total_profit DESC) AS profit_rank
FROM product_metrics
ORDER BY category, profit_rank;
"""

try:
    df_profit = con.execute(q3).df()
    
    # Interactive Element
    categories = df_profit['category'].unique()
    selected_category = st.selectbox("📌 Select a Product Category to deeply analyze its profitability:", categories)
    
    filtered_df = df_profit[df_profit['category'] == selected_category].head(10)
    
    top_product_name = filtered_df.iloc[0]['product_name']
    top_product_profit = filtered_df.iloc[0]['total_profit']
    
    st.success(f"**Insight & Conclusion:** Within the `{selected_category}` category, the data reveals that **{top_product_name}** is the definitive 'Cash Cow', independently generating **€{top_product_profit:,.2f}** in net profit. Inventory reserves and high-conversion ad placements should be aggressively allocated to this specific item.")
    
    col1, col2 = st.columns([1, 1.5])
    with col1:
        st.markdown(f"**Top 10 Products in {selected_category}**")
        st.dataframe(filtered_df[['profit_rank', 'product_name', 'total_profit', 'total_units_sold']], hide_index=True)
    with col2:
        fig3 = px.bar(filtered_df, x='product_name', y='total_profit', color='total_revenue', 
                      title=f"Net Profit vs Gross Revenue ({selected_category})",
                      color_continuous_scale='Viridis')
        st.plotly_chart(fig3, use_container_width=True)
except Exception as e:
    st.error(f"Error: {e}")

st.divider()

# ==========================================
# 4. Interactive LTV "Whale" Identification
# ==========================================
st.header("4. Target Marketing: Interactive LTV 'Whale' Identification")
st.markdown("""
**Analytical Objective:** Following the Pareto Principle, a small segment of the customer base typically generates the majority of revenue. The objective is to isolate these High-Lifetime Value (LTV) individuals for VIP marketing.  
**SQL Methodology:** The analysis utilizes `PERCENT_RANK()` to assign a percentile score to every customer based on their historical spend, allowing for dynamic isolation of the top percentile tiers.
""")

# Interactive Element
st.markdown("🎚️ **Interactive SQL Parameter:** Adjust the slider to redefine what constitutes a 'VIP' customer.")
percentile_threshold = st.slider("Select the Top Percentile Tier to target:", min_value=1, max_value=20, value=5, step=1)
sql_threshold = percentile_threshold / 100.0

q4 = f"""
WITH customer_ltv AS (
    SELECT 
        c.customer_id,
        c.first_name,
        c.last_name,
        c.country,
        SUM(oi.quantity * oi.unit_price) AS lifetime_value
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'Completed'
    GROUP BY c.customer_id, c.first_name, c.last_name, c.country
),
ranked_customers AS (
    SELECT 
        customer_id,
        first_name,
        last_name,
        country,
        lifetime_value,
        PERCENT_RANK() OVER (ORDER BY lifetime_value DESC) AS percentile_rank
    FROM customer_ltv
)
SELECT * FROM ranked_customers
WHERE percentile_rank <= {sql_threshold}
ORDER BY lifetime_value DESC;
"""

try:
    df_whales = con.execute(q4).df()
    
    st.success(f"**Insight & Conclusion:** The parameterized SQL query successfully isolated **{len(df_whales)} users** in the Top {percentile_threshold}%. The scatter plot maps their geographic distribution, suggesting where physical marketing or regional discounts would be most effective.")
    
    col1, col2 = st.columns([1.5, 1])
    with col1:
        fig4 = px.scatter(df_whales, x='customer_id', y='lifetime_value', color='country', size='lifetime_value',
                          title=f"Geographic Distribution of Top {percentile_threshold}% Customers",
                          hover_name='first_name')
        st.plotly_chart(fig4, use_container_width=True)
    with col2:
        st.markdown("**VIP Roster Data Table**")
        st.dataframe(df_whales[['first_name', 'last_name', 'country', 'lifetime_value']].head(10), hide_index=True)
        
except Exception as e:
    st.error(f"Error: {e}")
