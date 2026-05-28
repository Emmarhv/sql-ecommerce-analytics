-- ==============================================================================
-- 03_advanced_queries.sql
-- Description: Advanced analytical queries answering business questions.
-- Features: Window Functions, CTEs, Date/Time Manipulation, Complex JOINs.
-- Dialect: PostgreSQL / DuckDB
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- Q1: Month-over-Month (MoM) Revenue Growth (Using Window Functions)
-- Business Value: Track how overall sales are growing or shrinking each month.
-- ------------------------------------------------------------------------------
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


-- ------------------------------------------------------------------------------
-- Q2: Customer Cohort Retention Analysis (Using CTEs and Date Math)
-- Business Value: Analyze if users acquired in a specific month keep returning.
-- ------------------------------------------------------------------------------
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
    -- Calculate months since first purchase (month 0, month 1, etc.)
    EXTRACT(year FROM age(activity_month, cohort_month)) * 12 + 
    EXTRACT(month FROM age(activity_month, cohort_month)) AS month_index,
    active_customers
FROM cohort_activity
ORDER BY cohort_month, month_index;


-- ------------------------------------------------------------------------------
-- Q3: Product Profitability and Ranking (Using Window Functions & Aggregations)
-- Business Value: Identify the most profitable products and rank them by category.
-- ------------------------------------------------------------------------------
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
    -- Rank products within their category based on profit
    RANK() OVER (PARTITION BY category ORDER BY total_profit DESC) AS profit_rank
FROM product_metrics
ORDER BY category, profit_rank;


-- ------------------------------------------------------------------------------
-- Q4: Identifying "Whales" (Top 5% Customers by Lifetime Value)
-- Business Value: Find the VIP customers for targeted marketing campaigns.
-- ------------------------------------------------------------------------------
WITH customer_ltv AS (
    SELECT 
        c.customer_id,
        c.first_name,
        c.last_name,
        SUM(oi.quantity * oi.unit_price) AS lifetime_value
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'Completed'
    GROUP BY c.customer_id, c.first_name, c.last_name
),
ranked_customers AS (
    SELECT 
        customer_id,
        first_name,
        last_name,
        lifetime_value,
        PERCENT_RANK() OVER (ORDER BY lifetime_value DESC) AS percentile_rank
    FROM customer_ltv
)
SELECT 
    customer_id,
    first_name,
    last_name,
    lifetime_value
FROM ranked_customers
WHERE percentile_rank <= 0.05 -- Top 5%
ORDER BY lifetime_value DESC;
