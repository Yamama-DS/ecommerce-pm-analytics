import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

os.makedirs('data/processed', exist_ok=True)
sns.set_theme(style='whitegrid', palette='muted')

orders    = pd.read_csv('data/raw/orders.csv', parse_dates=['order_date'])
customers = pd.read_csv('data/raw/customers.csv')
products  = pd.read_csv('data/raw/products.csv')

df = orders.merge(customers, on='customer_id').merge(products[['product_id','category']], on='product_id')
delivered = df[df['status'] == 'Delivered']

# Plot 1: Monthly Revenue
monthly = delivered.resample('ME', on='order_date')['revenue'].sum().reset_index()
plt.figure(figsize=(14, 5))
plt.plot(monthly['order_date'], monthly['revenue'], marker='o', linewidth=2)
plt.title('Monthly Revenue Trend', fontsize=16, fontweight='bold')
plt.xlabel('Month'); plt.ylabel('Revenue ($)')
plt.tight_layout(); plt.savefig('data/processed/monthly_revenue.png', dpi=150); plt.show()

# Plot 2: Revenue by Category
cat_rev = delivered.groupby('category')['revenue'].sum().sort_values()
plt.figure(figsize=(10, 5))
cat_rev.plot(kind='barh', color=sns.color_palette('viridis', len(cat_rev)))
plt.title('Revenue by Category', fontsize=16, fontweight='bold')
plt.xlabel('Revenue ($)')
plt.tight_layout(); plt.savefig('data/processed/category_revenue.png', dpi=150); plt.show()

# Plot 3: Customer Segment Distribution
seg = customers['segment'].value_counts()
plt.figure(figsize=(7, 7))
plt.pie(seg, labels=seg.index, autopct='%1.1f%%', startangle=90,
        colors=sns.color_palette('Set2'))
plt.title('Customer Segments', fontsize=16, fontweight='bold')
plt.tight_layout(); plt.savefig('data/processed/segments.png', dpi=150); plt.show()

print("✅ EDA complete! 3 charts saved in data/processed/")