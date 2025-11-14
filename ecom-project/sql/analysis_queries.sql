-- ============================================================================
-- E-COMMERCE DATA ANALYSIS QUERIES
-- ============================================================================
-- This file contains analytical queries for the e-commerce database
-- Run these queries using: sqlite3 ecom.db < analysis_queries.sql
-- Or open the database and run queries individually
-- ============================================================================

-- ============================================================================
-- Query 1: Total Revenue by Customer
-- ============================================================================
-- Shows the total amount spent by each customer across all their orders
-- ============================================================================

SELECT 
    c.customer_id,
    c.name,
    c.email,
    COALESCE(SUM(p.amount), 0) AS total_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders
FROM 
    customers c
LEFT JOIN 
    orders o ON c.customer_id = o.customer_id
LEFT JOIN 
    payments p ON o.order_id = p.order_id
GROUP BY 
    c.customer_id, c.name, c.email
ORDER BY 
    total_revenue DESC
LIMIT 20;


-- ============================================================================
-- Query 2: Complete Order Details
-- ============================================================================
-- Comprehensive view of orders with customer, product, and payment information
-- ============================================================================

SELECT 
    o.order_id,
    o.order_date,
    o.status,
    c.name AS customer_name,
    c.email AS customer_email,
    p.product_name,
    p.category,
    oi.quantity,
    oi.subtotal AS item_subtotal,
    pymt.amount AS payment_amount,
    pymt.payment_method,
    pymt.payment_date
FROM 
    orders o
JOIN 
    customers c ON o.customer_id = c.customer_id
JOIN 
    order_items oi ON o.order_id = oi.order_id
JOIN 
    products p ON oi.product_id = p.product_id
LEFT JOIN 
    payments pymt ON o.order_id = pymt.order_id
ORDER BY 
    o.order_date DESC, o.order_id
LIMIT 50;


-- ============================================================================
-- Query 3: Top 10 Products by Quantity Sold
-- ============================================================================
-- Identifies the best-selling products based on total quantity ordered
-- ============================================================================

SELECT 
    p.product_id,
    p.product_name,
    p.category,
    p.price,
    SUM(oi.quantity) AS total_quantity_sold,
    COUNT(DISTINCT oi.order_id) AS number_of_orders,
    SUM(oi.subtotal) AS total_revenue
FROM 
    products p
JOIN 
    order_items oi ON p.product_id = oi.product_id
JOIN 
    orders o ON oi.order_id = o.order_id
WHERE 
    o.status = 'completed'
GROUP BY 
    p.product_id, p.product_name, p.category, p.price
ORDER BY 
    total_quantity_sold DESC
LIMIT 10;


-- ============================================================================
-- Query 4: Revenue Grouped by Payment Method
-- ============================================================================
-- Analyzes revenue distribution across different payment methods
-- ============================================================================

SELECT 
    payment_method,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_revenue,
    AVG(amount) AS average_transaction_amount,
    MIN(amount) AS min_transaction,
    MAX(amount) AS max_transaction
FROM 
    payments
GROUP BY 
    payment_method
ORDER BY 
    total_revenue DESC;


-- ============================================================================
-- Query 5: Customer-wise Order Count and Total Order Value
-- ============================================================================
-- Provides customer statistics including order count and total spending
-- ============================================================================

SELECT 
    c.customer_id,
    c.name,
    c.email,
    c.created_at AS customer_since,
    COUNT(DISTINCT o.order_id) AS order_count,
    COUNT(DISTINCT CASE WHEN o.status = 'completed' THEN o.order_id END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN o.status = 'pending' THEN o.order_id END) AS pending_orders,
    COUNT(DISTINCT CASE WHEN o.status = 'processing' THEN o.order_id END) AS processing_orders,
    COUNT(DISTINCT CASE WHEN o.status = 'cancelled' THEN o.order_id END) AS cancelled_orders,
    COALESCE(SUM(CASE WHEN o.status = 'completed' THEN p.amount END), 0) AS total_order_value,
    COALESCE(AVG(CASE WHEN o.status = 'completed' THEN p.amount END), 0) AS average_order_value
FROM 
    customers c
LEFT JOIN 
    orders o ON c.customer_id = o.customer_id
LEFT JOIN 
    payments p ON o.order_id = p.order_id
GROUP BY 
    c.customer_id, c.name, c.email, c.created_at
HAVING 
    order_count > 0
ORDER BY 
    total_order_value DESC, order_count DESC;


-- ============================================================================
-- Query 6: Monthly Revenue Trend
-- ============================================================================
-- Shows revenue trends by month
-- ============================================================================

SELECT 
    strftime('%Y-%m', order_date) AS month,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(p.amount) AS monthly_revenue,
    AVG(p.amount) AS average_order_value
FROM 
    orders o
JOIN 
    payments p ON o.order_id = p.order_id
WHERE 
    o.status = 'completed'
GROUP BY 
    strftime('%Y-%m', order_date)
ORDER BY 
    month;


-- ============================================================================
-- Query 7: Product Category Performance
-- ============================================================================
-- Analyzes revenue and sales by product category
-- ============================================================================

SELECT 
    p.category,
    COUNT(DISTINCT oi.order_id) AS order_count,
    SUM(oi.quantity) AS total_quantity_sold,
    SUM(oi.subtotal) AS category_revenue,
    AVG(oi.subtotal) AS average_item_value,
    COUNT(DISTINCT p.product_id) AS unique_products
FROM 
    products p
JOIN 
    order_items oi ON p.product_id = oi.product_id
JOIN 
    orders o ON oi.order_id = o.order_id
WHERE 
    o.status = 'completed'
GROUP BY 
    p.category
ORDER BY 
    category_revenue DESC;


-- ============================================================================
-- Query 8: Customer Lifetime Value Analysis
-- ============================================================================
-- Calculates customer lifetime value and identifies high-value customers
-- ============================================================================

SELECT 
    c.customer_id,
    c.name,
    c.email,
    MIN(o.order_date) AS first_order_date,
    MAX(o.order_date) AS last_order_date,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(p.amount) AS lifetime_value,
    AVG(p.amount) AS average_order_value,
    CASE 
        WHEN SUM(p.amount) >= 1000 THEN 'High Value'
        WHEN SUM(p.amount) >= 500 THEN 'Medium Value'
        ELSE 'Low Value'
    END AS customer_segment
FROM 
    customers c
JOIN 
    orders o ON c.customer_id = o.customer_id
JOIN 
    payments p ON o.order_id = p.order_id
WHERE 
    o.status = 'completed'
GROUP BY 
    c.customer_id, c.name, c.email
ORDER BY 
    lifetime_value DESC;

