import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

orders    = pd.read_csv('data/raw/orders.csv', parse_dates=['order_date'])
delivered = orders[orders['status'] == 'Delivered'].copy()

delivered['order_month'] = delivered['order_date'].dt.to_period('M')
first_purchase = delivered.groupby('customer_id')['order_month'].min().reset_index()
first_purchase.columns = ['customer_id', 'cohort_month']

delivered = delivered.merge(first_purchase, on='customer_id')
delivered['period_number'] = (
    delivered['order_month'].astype(int) - delivered['cohort_month'].astype(int)
)

cohort_data = delivered.groupby(['cohort_month', 'period_number'])['customer_id'].nunique().reset_index()
cohort_pivot = cohort_data.pivot_table(index='cohort_month', columns='period_number', values='customer_id')

cohort_size = cohort_pivot.iloc[:, 0]
retention   = cohort_pivot.divide(cohort_size, axis=0).round(3)

plt.figure(figsize=(16, 10))
sns.heatmap(retention.iloc[:12, :12], annot=True, fmt='.0%',
            cmap='YlGnBu', linewidths=0.5, annot_kws={'size': 9})
plt.title('Customer Retention Cohort Analysis', fontsize=18, fontweight='bold')
plt.xlabel('Months Since First Purchase')
plt.ylabel('Cohort Month')
plt.tight_layout()
plt.savefig('data/processed/cohort_retention.png', dpi=150)
plt.show()
print("✅ Cohort analysis done!")