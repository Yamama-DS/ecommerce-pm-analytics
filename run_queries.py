import pandas as pd
import sqlite3
import os

# Load CSVs
orders    = pd.read_csv('data/raw/orders.csv')
customers = pd.read_csv('data/raw/customers.csv')
products  = pd.read_csv('data/raw/products.csv')

# Create SQLite database
conn = sqlite3.connect('data/ecommerce.db')
orders.to_sql('orders',    conn, if_exists='replace', index=False)
customers.to_sql('customers', conn, if_exists='replace', index=False)
products.to_sql('products',  conn, if_exists='replace', index=False)

print("✅ Database created!\n")

# Run queries
queries = {
    "Monthly Revenue": """
        SELECT strftime('%Y-%m', order_date) AS month,
               ROUND(SUM(revenue),2) AS total_revenue,
               COUNT(DISTINCT order_id) AS total_orders
        FROM orders WHERE status='Delivered'
        GROUP BY 1 ORDER BY 1""",

    "Category Performance": """
        SELECT p.category,
               ROUND(SUM(o.revenue),2) AS revenue,
               ROUND(SUM(o.profit)*100.0/SUM(o.revenue),2) AS margin_pct
        FROM orders o JOIN products p ON o.product_id=p.product_id
        WHERE o.status='Delivered'
        GROUP BY p.category ORDER BY revenue DESC""",

    "Customer CLV by Segment": """
        SELECT c.segment,
               COUNT(DISTINCT c.customer_id) AS customers,
               ROUND(AVG(sub.total_revenue),2) AS avg_clv
        FROM customers c
        JOIN (SELECT customer_id, SUM(revenue) AS total_revenue
              FROM orders WHERE status='Delivered'
              GROUP BY customer_id) sub ON c.customer_id=sub.customer_id
        GROUP BY c.segment""",

    "Return Rate by Category": """
        SELECT p.category,
               ROUND(COUNT(CASE WHEN o.status='Returned' THEN 1 END)*100.0/COUNT(*),2) AS return_rate_pct
        FROM orders o JOIN products p ON o.product_id=p.product_id
        GROUP BY p.category ORDER BY return_rate_pct DESC"""
}

for name, query in queries.items():
    print(f"\n{'='*50}")
    print(f"📊 {name}")
    print('='*50)
    df = pd.read_sql_query(query, conn)
    print(df.to_string(index=False))

conn.close()
print("\n✅ All SQL queries done!")