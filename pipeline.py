#D3. Reusable pipeline

import pandas as pd
RAW_FILE = "orders_raw.csv"


def clean(raw, stores):

    raw = raw.drop_duplicates()
    raw = raw[raw["city"] != "test"]
    raw = raw.drop("city", axis=1)
    raw = raw.merge(stores, on="store_id", how="left")
    raw["order_ts"] = pd.to_datetime(raw["order_ts"])

    return raw

#Add the check() function. This function prints A1 reconciliation figures.
def check(raw, clean):

    print("Raw rows:", len(raw))
    print("Duplicates removed:", raw.duplicated().sum())

    print("Test records removed:",
          (raw.drop_duplicates()["city"] == "test").sum())

    print("Clean rows:", len(clean))
    print("Cancelled:", (clean["status"] == "cancelled").sum())
    print("Delivered:", (clean["status"] == "delivered").sum())

#Adding summarize() function. This calculates the three A3 results
def summarize(clean):

    delivered = clean[clean["status"] == "delivered"]

    total = len(delivered)

    within_10 = (delivered["delivery_minutes"] <= 10).sum()

    print("\nOverall compliance:",round(within_10 / total * 100, 2), "%")

    print("\nCompliance by city:")

    for city, data in delivered.groupby("city"):
       compliance = (data["delivery_minutes"] <= 10).mean() * 100
       print(city, ":", round(compliance,2), "%")

    print("\nWorst performing cluster:")

    cluster = delivered.groupby(["city", "cluster"]).apply(lambda x: (x["delivery_minutes"] <= 10).mean() * 100,include_groups=False)
    #include_groups=False tells Pandas not to include the grouping columns (city and cluster) inside the data passed to the apply() function

    print(cluster.idxmin(), ":", round(cluster.min(),2), "%")     #idxmin() returns the index or label of the smallest value

#Adding summarize() function. This calculates the three A3 results
def summarize(clean):

    delivered = clean[clean["status"] == "delivered"]

    total = len(delivered)

    within_10 = (delivered["delivery_minutes"] <= 10).sum()

    print("\nOverall compliance:",round(within_10 / total * 100, 2), "%")

    print("\nCompliance by city:")

    for city, data in delivered.groupby("city"):
       compliance = (data["delivery_minutes"] <= 10).mean() * 100
       print(city, ":", round(compliance,2), "%")

    print("\nWorst performing cluster:")

    cluster = delivered.groupby(["city", "cluster"]).apply(lambda x: (x["delivery_minutes"] <= 10).mean() * 100,include_groups=False)
    #include_groups=False tells Pandas not to include the grouping columns (city and cluster) inside the data passed to the apply() function

    print(cluster.idxmin(), ":", round(cluster.min(),2), "%")     #idxmin() returns the index or label of the smallest value

#Adding the final execution code
if __name__ == "__main__":

    raw = pd.read_csv(RAW_FILE)
    stores = pd.read_csv("dark_stores.csv")

    cleaned = clean(raw, stores)
    check(raw, cleaned)
    summarize(cleaned)

    cleaned.to_csv("orders_clean.csv", index=False)
