# -*- coding: utf-8 -*-
"""
Created on Mon Dec  7 19:58:02 2026

@author: sumit
"""


import pandas as pd
import numpy as np
import os

# ==========================================
# SUPPLY CHAIN ANALYTICS
# NORTHSTAR DISTRIBUTION PVT. LTD.
# ==========================================

np.random.seed(42)

# Create folders
os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

# ==========================================
# 1. WAREHOUSE DATA
# ==========================================

warehouses = pd.DataFrame({
    "Warehouse_ID": [f"WH{i:03d}" for i in range(1, 9)],
    "Warehouse": [
        "Mumbai", "Delhi", "Bengaluru", "Chennai",
        "Hyderabad", "Pune", "Kolkata", "Ahmedabad"
    ],
    "State": [
        "Maharashtra", "Delhi", "Karnataka", "Tamil Nadu",
        "Telangana", "Maharashtra", "West Bengal", "Gujarat"
    ],
    "Capacity_Units": np.random.randint(50000, 150000, 8)
})

# ==========================================
# 2. SUPPLIER DATA
# ==========================================

supplier_ids = [f"SUP{i:04d}" for i in range(1, 101)]

suppliers = pd.DataFrame({
    "Supplier_ID": supplier_ids,
    "Supplier_Name": [
        f"Supplier {i}" for i in range(1, 101)
    ],
    "Supplier_City": np.random.choice(
        ["Mumbai", "Delhi", "Pune", "Chennai",
         "Bengaluru", "Ahmedabad", "Jaipur"],
        100
    ),
    "Payment_Terms": np.random.choice(
        [15, 30, 45, 60], 100
    ),
    "Supplier_Rating": np.round(
        np.random.uniform(2.5, 5.0, 100), 1
    )
})

# ==========================================
# 3. PRODUCT DATA
# ==========================================

product_ids = [f"SKU{i:05d}" for i in range(1, 501)]

categories = [
    "Electronics", "Home Appliances",
    "Office Supplies", "Accessories", "Furniture"
]

products = pd.DataFrame({
    "Product_ID": product_ids,
    "Product_Name": [
        f"Product {i}" for i in range(1, 501)
    ],
    "Category": np.random.choice(categories, 500),
    "Supplier_ID": np.random.choice(supplier_ids, 500),
    "Unit_Cost": np.round(
        np.random.uniform(100, 25000, 500), 2
    ),
    "Selling_Price": np.round(
        np.random.uniform(200, 40000, 500), 2
    ),
    "Lead_Time_Days": np.random.randint(3, 31, 500)
})

# ==========================================
# 4. CUSTOMER ORDERS
# ==========================================

number_of_orders = 5000

order_dates = pd.to_datetime(
    np.random.choice(
        pd.date_range("2025-01-01", "2025-12-31"),
        number_of_orders
    )
)

orders = pd.DataFrame({
    "Order_ID": [
        f"ORD{i:06d}" for i in range(1, number_of_orders + 1)
    ],
    "Order_Date": order_dates,
    "Warehouse_ID": np.random.choice(
        warehouses["Warehouse_ID"], number_of_orders
    ),
    "Customer_ID": [
        f"CUST{i:05d}" for i in np.random.randint(1, 2001, number_of_orders)
    ],
    "Order_Status": np.random.choice(
        ["Completed", "Cancelled", "Pending"],
        number_of_orders,
        p=[0.85, 0.08, 0.07]
    )
})

# ==========================================
# 5. ORDER ITEMS
# ==========================================

item_rows = []

for order_id in orders["Order_ID"]:
    number_of_items = np.random.randint(1, 6)

    selected_products = np.random.choice(
        product_ids, number_of_items, replace=False
    )

    for product_id in selected_products:
        quantity = np.random.randint(1, 21)

        item_rows.append({
            "Order_ID": order_id,
            "Product_ID": product_id,
            "Quantity": quantity
        })

order_items = pd.DataFrame(item_rows)

# Add product prices
order_items = order_items.merge(
    products[["Product_ID", "Selling_Price"]],
    on="Product_ID",
    how="left"
)

order_items["Sales_Amount"] = (
    order_items["Quantity"] *
    order_items["Selling_Price"]
)

order_items.drop(
    columns=["Selling_Price"], inplace=True
)

# ==========================================
# 6. SHIPMENT DATA
# ==========================================

shipments = orders[
    ["Order_ID", "Order_Date", "Warehouse_ID"]
].copy()

shipments["Shipment_ID"] = [
    f"SHP{i:06d}" for i in range(1, number_of_orders + 1)
]

shipments["Expected_Delivery_Date"] = (
    shipments["Order_Date"] +
    pd.to_timedelta(np.random.randint(3, 9, number_of_orders), unit="D")
)

shipments["Actual_Delivery_Date"] = (
    shipments["Expected_Delivery_Date"] +
    pd.to_timedelta(
        np.random.randint(-2, 8, number_of_orders), unit="D"
    )
)

shipments["Shipping_Cost"] = np.round(
    np.random.uniform(100, 3000, number_of_orders), 2
)

shipments["Shipment_Status"] = np.where(
    shipments["Actual_Delivery_Date"] >
    shipments["Expected_Delivery_Date"],
    "Delayed",
    "On Time"
)

# ==========================================
# 7. PURCHASE ORDERS
# ==========================================

number_of_pos = 2500

po_dates = pd.to_datetime(
    np.random.choice(
        pd.date_range("2025-01-01", "2025-12-31"),
        number_of_pos
    )
)

purchase_orders = pd.DataFrame({
    "PO_ID": [
        f"PO{i:06d}" for i in range(1, number_of_pos + 1)
    ],
    "Supplier_ID": np.random.choice(
        supplier_ids, number_of_pos
    ),
    "Product_ID": np.random.choice(
        product_ids, number_of_pos
    ),
    "PO_Date": po_dates,
    "Quantity_Ordered": np.random.randint(
        50, 1000, number_of_pos
    )
})

purchase_orders = purchase_orders.merge(
    products[["Product_ID", "Unit_Cost", "Lead_Time_Days"]],
    on="Product_ID",
    how="left"
)

purchase_orders["Expected_Receipt_Date"] = (
    purchase_orders["PO_Date"] +
    pd.to_timedelta(
        purchase_orders["Lead_Time_Days"], unit="D"
    )
)

purchase_orders["Actual_Receipt_Date"] = (
    purchase_orders["Expected_Receipt_Date"] +
    pd.to_timedelta(
        np.random.randint(-3, 12, number_of_pos), unit="D"
    )
)

purchase_orders["Purchase_Amount"] = (
    purchase_orders["Quantity_Ordered"] *
    purchase_orders["Unit_Cost"]
)

purchase_orders.drop(
    columns=["Unit_Cost", "Lead_Time_Days"],
    inplace=True
)

# ==========================================
# 8. INVENTORY SNAPSHOT
# ==========================================

inventory = pd.MultiIndex.from_product(
    [product_ids, warehouses["Warehouse_ID"]],
    names=["Product_ID", "Warehouse_ID"]
).to_frame(index=False)

inventory["Stock_On_Hand"] = np.random.randint(
    0, 1500, len(inventory)
)

inventory["Reorder_Level"] = np.random.randint(
    100, 500, len(inventory)
)

inventory["Inventory_Date"] = pd.Timestamp("2025-12-31")

# Add product cost
inventory = inventory.merge(
    products[["Product_ID", "Unit_Cost"]],
    on="Product_ID",
    how="left"
)

inventory["Inventory_Value"] = (
    inventory["Stock_On_Hand"] *
    inventory["Unit_Cost"]
)

# ==========================================
# 9. SAVE ALL DATASETS
# ==========================================

datasets = {
    "warehouses": warehouses,
    "suppliers": suppliers,
    "products": products,
    "orders": orders,
    "order_items": order_items,
    "shipments": shipments,
    "purchase_orders": purchase_orders,
    "inventory": inventory
}

for name, df in datasets.items():
    df.to_csv(f"data/raw/{name}.csv", index=False)
    print(name, ":", df.shape)

print("\nAll supply chain datasets generated successfully!")
