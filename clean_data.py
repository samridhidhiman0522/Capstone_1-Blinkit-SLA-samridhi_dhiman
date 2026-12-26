## creating clean.py

import pandas as pd

orders = pd.read_csv("orders_raw.csv")
stores = pd.read_csv("dark_stores.csv")

# Remove exact duplicate records i.e. keeping one copy and removing the other because we dont want duplicacy. *WE HAVE 240 DUPLICATE ROWS* .
orders = orders.drop_duplicates()
duplicates_removed = 20702 - len(orders)


##If we don't remove duplicates, the same order may be counted more than once.

# we have 30 artificial test records present in our dataset we have to remove those also
test_records = orders[orders["city"] == "test"]

print(test_records.head(10))
print("Total test records:", len(test_records))

# Remove test records from the dataset and assign the filtered dataset (without test records) to the variable 'orders'.
test_records_removed = (orders["city"] == "test").sum()

orders = orders[orders["city"] != "test"]


##If we don't remove test records, fake orders may affect our results.

#replace city with the city from dark_stores.csv via a merge on store_id, so no spelling variants remain, and bring in its cluster column too

# Remove the old city column
orders = orders.drop("city",axis=1)

# Add correct city and cluster from dark_stores.csv
orders = orders.merge(stores, on="store_id", how="left")


##If we don't replace the city names, different spellings of the same city may create confusion and inconsistency in the analysis.
##If cluster information is not added, delivery performance cannot be properly compared across different store clusters.

orders.info()

# Converting order timestamp into datetime format
orders["order_ts"] = pd.to_datetime(orders["order_ts"])

print(orders["order_ts"].dtype)

# Save cleaned dataset
orders.to_csv("orders_clean.csv", index=False)        #index=False prevents from adding an unnecessary index column to the CSV file.

print("Cleaning completed!")

# reconciliation table
print("Raw rows:", 20702)
print("Duplicates removed:", 240)
print("Test records removed:", 30)
print("Clean rows:", len(orders))
print("Cancelled orders:", (orders["status"] == "cancelled").sum())
print("Delivered orders:", (orders["status"] == "delivered").sum())

# Final dataset validation
print("Total cleaned records:", len(orders))
print("Duplicate rows:", orders.duplicated().sum())
print("Unique cities:", orders["city"].unique())
print("Missing delivery times:", orders["delivery_minutes"].isnull().sum())
print("Data type of order_ts:", orders["order_ts"].dtype)
