import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker()
np.random.seed(42)
random.seed(42)

N_CUSTOMERS  = 5000
N_ORDERS     = 20000
CATEGORIES   = ['Electronics', 'Clothing', 'Home & Kitchen', 'Sports', 'Beauty']
START_DATE   = datetime(2022, 1, 1)
END_DATE     = datetime(2024, 12, 31)

customers = pd.DataFrame({
    'customer_id'  : [f'CUST{str(i).zfill(5)}' for i in range(1, N_CUSTOMERS+1)],
    'name'         : [fake.name() for _ in range(N_CUSTOMERS)],
    'email'        : [fake.email() for _ in range(N_CUSTOMERS)],
    'city'         : [fake.city() for _ in range(N_CUSTOMERS)],
    'signup_date'  : [fake.date_between(START_DATE, END_DATE) for _ in range(N_CUSTOMERS)],
    'segment'      : np.random.choice(['Premium', 'Regular', 'Budget'], N_CUSTOMERS, p=[0.2, 0.5, 0.3])
})

products = pd.DataFrame({
    'product_id'  : [f'PROD{str(i).zfill(4)}' for i in range(1, 201)],
    'product_name': [fake.bs().title() for _ in range(200)],
    'category'    : np.random.choice(CATEGORIES, 200),
    'price'       : np.round(np.random.uniform(10, 2000, 200), 2),
    'cost'        : None
})
products['cost'] = np.round(products['price'] * np.random.uniform(0.4, 0.7, 200), 2)

def rand_date(start, end):
    return start + timedelta(days=random.randint(0, (end - start).days))

orders = pd.DataFrame({
    'order_id'      : [f'ORD{str(i).zfill(6)}' for i in range(1, N_ORDERS+1)],
    'customer_id'   : np.random.choice(customers['customer_id'], N_ORDERS),
    'product_id'    : np.random.choice(products['product_id'], N_ORDERS),
    'order_date'    : [rand_date(START_DATE, END_DATE) for _ in range(N_ORDERS)],
    'quantity'      : np.random.randint(1, 6, N_ORDERS),
    'discount_pct'  : np.random.choice([0, 5, 10, 15, 20], N_ORDERS, p=[0.5,0.2,0.15,0.1,0.05]),
    'status'        : np.random.choice(['Delivered','Returned','Cancelled'], N_ORDERS, p=[0.8,0.12,0.08])
})

orders = orders.merge(products[['product_id','price','cost']], on='product_id')
orders['revenue']  = orders['quantity'] * orders['price'] * (1 - orders['discount_pct']/100)
orders['profit']   = orders['quantity'] * (orders['price'] - orders['cost']) * (1 - orders['discount_pct']/100)
orders['order_date'] = pd.to_datetime(orders['order_date'])

import os
os.makedirs('data/raw', exist_ok=True)
customers.to_csv('data/raw/customers.csv', index=False)
products.to_csv('data/raw/products.csv', index=False)
orders.to_csv('data/raw/orders.csv', index=False)

print("✅ Data generated successfully!")
print(f"   Customers : {len(customers)}")
print(f"   Products  : {len(products)}")
print(f"   Orders    : {len(orders)}")