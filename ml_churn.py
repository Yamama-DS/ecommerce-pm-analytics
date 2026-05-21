import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.preprocessing import LabelEncoder
import matplotlib.pyplot as plt

orders    = pd.read_csv('data/raw/orders.csv', parse_dates=['order_date'])
customers = pd.read_csv('data/raw/customers.csv')

delivered = orders[orders['status'] == 'Delivered']
max_date  = delivered['order_date'].max()

rfm = delivered.groupby('customer_id').agg(
    recency   = ('order_date',  lambda x: (max_date - x.max()).days),
    frequency = ('order_id',    'count'),
    monetary  = ('revenue',     'sum'),
    avg_order = ('revenue',     'mean')
).reset_index()

rfm = rfm.merge(customers[['customer_id','segment']], on='customer_id')
rfm['churned'] = (rfm['recency'] > 90).astype(int)

le = LabelEncoder()
rfm['segment_enc'] = le.fit_transform(rfm['segment'])

features = ['recency', 'frequency', 'monetary', 'avg_order', 'segment_enc']
X = rfm[features]
y = rfm['churned']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = GradientBoostingClassifier(n_estimators=200, max_depth=4, learning_rate=0.05, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:,1]

print("\n📊 Churn Prediction Results")
print("="*40)
print(classification_report(y_test, y_pred))
print(f"ROC-AUC Score: {roc_auc_score(y_test, y_prob):.4f}")

plt.figure(figsize=(8, 5))
feat_imp = pd.Series(model.feature_importances_, index=features).sort_values()
feat_imp.plot(kind='barh', color='steelblue')
plt.title('Churn Model — Feature Importance', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('data/processed/churn_feature_importance.png', dpi=150)
plt.show()
print("✅ Churn model complete!")