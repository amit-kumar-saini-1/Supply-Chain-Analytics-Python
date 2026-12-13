# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 13:55:57 2026

@author: sumit
"""

import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns

warehouses = pd.read_csv("data/raw/warehouses.csv")
suppliers = pd.read_csv("data/raw/suppliers.csv")
products = pd.read_csv("data/raw/products.csv")
orders = pd.read_csv("data/raw/orders.csv")
order_items = pd.read_csv("data/raw/order_items.csv")
shipments = pd.read_csv("data/raw/shipments.csv")
purchase_orders = pd.read_csv("data/raw/purchase_orders.csv")
inventory = pd.read_csv("data/raw/inventory.csv")

#---------------------------------------------------------------
# --- Total Sales Revenue ---

# Table merge
sale_data = pd.merge(
            order_items,
            orders [["Order_ID","Order_Date", "Order_Status","Warehouse_ID"]],
            on= "Order_ID",
            how="left")

print(sale_data)

# Revenue from completed orders only

#Filter for complete orders
complete_sales = sale_data[sale_data["Order_Status"]== "Completed"]

total_revenue = complete_sales["Sales_Amount"].sum()

print("Total Sales Revenue", round(total_revenue,2))

#----------------------------------------------------------------
# --- Total Completed Orders ---

total_completed_orders =complete_sales["Order_ID"].nunique()

print("Total Completed Orders", total_completed_orders)

#----------------------------------------------------------------
# --- Average Order Value ---

average_order_value = (total_revenue/total_completed_orders)

print("Average Order Value", round(average_order_value,2))

#-----------------------------------------------------------------
# Business interpretation
#- The company generated approximately ₹261.67 crore in revenue from completed orders.
#- Out of 5,000 total orders, 4,235 were completed.
#- The average completed order generated approximately ₹6.18 lakh in revenue.

#------------------------------------------------------------------
# --- Monthly sales analysis ---

# Convert Order_Date into datetime
complete_sales["Order_Date"] = pd.to_datetime(complete_sales["Order_Date"])

print(type(complete_sales))

# Extract month and year

complete_sales["Month"] = (complete_sales["Order_Date"].dt.to_period("M"))

# Calculate monthly revenue

monthly_sales = complete_sales.groupby("Month").agg(
    Monthly_Revenue=("Sales_Amount", "sum"),
    Completed_Orders=("Order_ID", "nunique")
).reset_index()

print(monthly_sales)

# Find the highest sales month

highest_sales_month = monthly_sales.sort_values(
    by="Monthly_Revenue",
    ascending=False
)

print(highest_sales_month.head(1))

#-----------------------------------------------------------------------
# --- Product Performance Analysis ---

# Product Performance Analysis (Merge, groupby, sort)

# Top 10 products by revenue

top_products = complete_sales.groupby("Product_ID").agg(
    Total_Quantity=("Quantity", "sum"),
    Total_Revenue=("Sales_Amount", "sum")
).reset_index()

# Add product names and categories

top_products = pd.merge(
    top_products,
    products[["Product_ID", "Product_Name", "Category"]],
    on="Product_ID",
    how="left"
)

# Sort by revenue
top_products = top_products.sort_values(
    by="Total_Revenue",
    ascending=False
)

# Display top 10 products
top_10_products = top_products.head(10)

print("\nTOP 10 PRODUCTS BY REVENUE")
print(top_10_products)

# Category-wise sales analysis (Merge, Groupby, Sort)

category_sales = complete_sales.merge(
    products[["Product_ID", "Category"]],
    on="Product_ID",
    how="left"
)

category_sales = category_sales.groupby("Category").agg(
    Total_Revenue=("Sales_Amount", "sum"),
    Total_Quantity=("Quantity", "sum")
).reset_index()

category_sales = category_sales.sort_values(
    by="Total_Revenue",
    ascending=False
)

print("\nCATEGORY-WISE SALES")
print(category_sales)

#--------------------------------------------------------------------------
# --- Warehouse Performance Analysis ---

# Warehouse Performance Analysis (Groupby,Merge,sort)

warehouse_sales = complete_sales.groupby("Warehouse_ID").agg(
    Total_Revenue=("Sales_Amount", "sum"),
    Total_Orders=("Order_ID", "nunique"),
    Total_Quantity=("Quantity", "sum")
).reset_index()

# Add warehouse names
warehouse_sales = pd.merge(
    warehouse_sales,
    warehouses[["Warehouse_ID", "Warehouse", "State"]],
    on="Warehouse_ID",
    how="left"
)

# Sort by revenue
warehouse_sales = warehouse_sales.sort_values(
    by="Total_Revenue",
    ascending=False
)

print("\nWAREHOUSE PERFORMANCE")
print(warehouse_sales)

# Highest revenue warehouse
best_warehouse = warehouse_sales.iloc[0]

print("\nTOP PERFORMING WAREHOUSE")
print("Warehouse:", best_warehouse["Warehouse"])
print("State:", best_warehouse["State"])
print("Revenue:", best_warehouse["Total_Revenue"])

#------------------------------------------------------------------
# --- Order Status Analysis ---

# Order Status Analysis 

order_status = orders["Order_Status"].value_counts().reset_index()

# Rename columns
order_status.columns = ["Order_Status", "Total_Orders"]

# Calculate percentage
order_status["Order_Percentage"] = (
    order_status["Total_Orders"] / order_status["Total_Orders"].sum()
) * 100

# Round percentage
order_status["Order_Percentage"] = order_status["Order_Percentage"].round(2)

print("\nORDER STATUS ANALYSIS")
print(order_status)

#--------------------------------------------------------------------
# ---Delivery Performance Analysis ---

# Convert date columns

shipments["Expected_Delivery_Date"] = pd.to_datetime(
    shipments["Expected_Delivery_Date"]
)

shipments["Actual_Delivery_Date"] = pd.to_datetime(
    shipments["Actual_Delivery_Date"]
)

# Calculate delivery performance

# Delivery Performance Analysis

shipments["Delay_Days"] = (
    shipments["Actual_Delivery_Date"] -
    shipments["Expected_Delivery_Date"]
).dt.days

shipments["Delivery_Status"] = np.where(
    shipments["Delay_Days"] <= 0,
    "On Time",
    "Delayed"
)

total_shipments = len(shipments)

on_time_deliveries = (
    shipments["Delivery_Status"] == "On Time"
).sum()

delayed_deliveries = (
    shipments["Delivery_Status"] == "Delayed"
).sum()

on_time_percentage = (
    on_time_deliveries / total_shipments
) * 100

average_delay = shipments.loc[
    shipments["Delay_Days"] > 0,
    "Delay_Days"
].mean()

print("\nDELIVERY PERFORMANCE ANALYSIS")
print("Total Shipments:", total_shipments)
print("On-Time Deliveries:", on_time_deliveries)
print("Delayed Deliveries:", delayed_deliveries)
print("On-Time Delivery Percentage:", round(on_time_percentage, 2), "%")
print("Average Delivery Delay:", round(average_delay, 2), "days")

#----------------------------------------------------------------
# --- Supplier Performance Analysis ---


# Convert date columns

purchase_orders["PO_Date"] = pd.to_datetime(
    purchase_orders["PO_Date"]
)

purchase_orders["Actual_Receipt_Date"] = pd.to_datetime(
    purchase_orders["Actual_Receipt_Date"]
)


# Supplier Performance Analysis

purchase_orders["Lead_Time_Days"] = (
    purchase_orders["Actual_Receipt_Date"] -
    purchase_orders["PO_Date"]
).dt.days

supplier_performance = purchase_orders.groupby("Supplier_ID").agg(
    Total_Purchase_Orders=("PO_ID", "nunique"),
    Total_Purchase_Amount=("Purchase_Amount", "sum"),
    Average_Lead_Time=("Lead_Time_Days", "mean")
).reset_index()

# Add supplier names
supplier_performance = pd.merge(
    supplier_performance,
    suppliers[["Supplier_ID", "Supplier_Name", "Supplier_City"]],
    on="Supplier_ID",
    how="left"
)

# Sort by average lead time
supplier_performance = supplier_performance.sort_values(
    by="Average_Lead_Time",
    ascending=False
)

print("\nSUPPLIER PERFORMANCE ANALYSIS")
print(supplier_performance.head(10))

#-------------------------------------------------------------------
# --- Inventory Analysis ---

#Identify stock status

# Inventory Analysis

inventory["Stock_Status"] = np.where(
    inventory["Stock_On_Hand"] <= inventory["Reorder_Level"],
    "Low Stock",
    "Sufficient Stock"
)

print("\nINVENTORY STOCK STATUS")
print(inventory["Stock_Status"].value_counts())

# Calculate inventory KPIs

total_stock_units = inventory["Stock_On_Hand"].sum()

total_inventory_value = inventory["Inventory_Value"].sum()

low_stock_items = (
    inventory["Stock_Status"] == "Low Stock"
).sum()

sufficient_stock_items = (
    inventory["Stock_Status"] == "Sufficient Stock"
).sum()

print("\nINVENTORY KPIs")
print("Total Stock Units:", total_stock_units)
print("Total Inventory Value:", round(total_inventory_value, 2))
print("Low Stock Records:", low_stock_items)
print("Sufficient Stock Records:", sufficient_stock_items)

# Warehouse-wise inventory analysis (Groupby, merge ,sort)

warehouse_inventory = inventory.groupby("Warehouse_ID").agg(
    Total_Stock=("Stock_On_Hand", "sum"),
    Inventory_Value=("Inventory_Value", "sum")
).reset_index()

warehouse_inventory = pd.merge(
    warehouse_inventory,
    warehouses[["Warehouse_ID", "Warehouse", "State"]],
    on="Warehouse_ID",
    how="left"
)

warehouse_inventory = warehouse_inventory.sort_values(
    by="Inventory_Value",
    ascending=False
)

print("\nWAREHOUSE-WISE INVENTORY")
print(warehouse_inventory)

#----------------------------------------------------------------
# --- Charts ---

# Monthly Revenue Trend

monthly_sales["Month"] = monthly_sales["Month"].astype(str)

plt.figure(figsize=(12, 6))

sns.lineplot(
    data=monthly_sales,
    x="Month",
    y="Monthly_Revenue",
    marker="o"
)

plt.title("Monthly Sales Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

#--------------------------------------------------------------------
# Top 10 Products by Revenue

plt.figure(figsize=(12, 6))

sns.barplot(
    data=top_10_products,
    x="Total_Revenue",
    y="Product_Name"
)

plt.title("Top 10 Products by Revenue")
plt.xlabel("Total Revenue")
plt.ylabel("Product Name")

plt.tight_layout()
plt.show()

#-------------------------------------------------------------------
# Category-wise Revenue

plt.figure(figsize=(10,6))

sns.barplot(
    data=category_sales,
    x="Category",
    y="Total_Revenue"
)

plt.title("Category-wise Sales Revenue")
plt.xlabel("Product Category")
plt.ylabel("Total Revenue")

plt.xticks(rotation=360)
plt.tight_layout()
plt.show()

#------------------------------------------------------------------
# Warehouse-wise Revenue

plt.figure(figsize=(10, 6))

sns.barplot(
    data=warehouse_sales,
    x="Warehouse",
    y="Total_Revenue"
)

plt.title("Warehouse-wise Sales Revenue")
plt.xlabel("Warehouse")
plt.ylabel("Total Revenue")

plt.xticks(rotation=360)
plt.tight_layout()
plt.show()

#-------------------------------------------------------------------
# Delivery Status Distribution

plt.figure(figsize=(8, 6))

sns.countplot(
    data=shipments,
    x="Delivery_Status"
)

plt.title("Delivery Status Distribution")
plt.xlabel("Delivery Status")
plt.ylabel("Number of Shipments")

plt.tight_layout()
plt.show()
#---------------------Done with the Project-------------------------------











