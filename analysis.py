import pandas as pd
import sqlite3

orders = pd.read_csv("orders_clean.csv")
orders["order_ts"] = pd.to_datetime(orders["order_ts"])

# Create SQLite connection and load cleaned data
connection = sqlite3.connect("blinkit.db")
orders.to_sql("orders", connection, if_exists="replace", index=False)

# Load SQL queries from the sql folder
with open("sql/A3_overall_compliance.sql") as f:
    overall_sql = pd.read_sql_query(f.read(), connection)

with open("sql/A3_city_compliance.sql") as f:
    city_sql = pd.read_sql_query(f.read(), connection)

with open("sql/A3_weekly_compliance.sql") as f:
    weekly_sql = pd.read_sql_query(f.read(), connection)
    print("\nWeekly SQL Results:")
print(weekly_sql)

with open("sql/B1_daypart_analysis.sql") as f:
    daypart_sql = pd.read_sql_query(f.read(), connection)

with open("sql/B2_cluster_ranking.sql") as f:
    cluster_sql = pd.read_sql_query(f.read(), connection)

  
# A3- Reproducing SQL Results Using Pandas


#This section calculates overall and city-wise SLA compliance using Pandas in(analysis.py). We will compare these results with SQL to verify that both methods produce the same figures.
# Overall compliance using Pandas
delivered = orders[orders["status"] == "delivered"]

total_delivered = len(delivered)
within_10 = (delivered["delivery_minutes"] <= 10).sum()
overall_compliance = round((within_10 / total_delivered)*100,2)

print("Total delivered orders:", total_delivered)
print("Orders within 10 minutes:", within_10)
print("Overall SLA Compliance:", overall_compliance,"%")
# City-wise compliance using Pandas

city_pandas = delivered.groupby("city").agg(total_delivered=("order_id", "count"),within_10=("delivery_minutes", lambda x: (x <= 10).sum())).reset_index()
city_pandas["compliance_percentage"] = round((city_pandas["within_10"] / city_pandas["total_delivered"]) * 100, 2)

print(city_pandas)
#Verifying SQL and Pandas results
print("Overall SQL Compliance:", overall_sql["compliance_percentage"].iloc[0])

print("Overall Pandas Compliance:", overall_compliance)

print("\nCity-wise SQL Results:")
print(city_sql)

print("City-wise Pandas Results:")
print(city_pandas)

print("\nCity-wise comparison:")
print(city_sql[["city", "compliance_percentage"]])
print(city_pandas[["city", "compliance_percentage"]])

# results of both approaches are same




#B3. By category
#compliance per product category

# Use delivered orders only
category_orders = orders[orders["status"] == "delivered"].copy()

# Calculate orders and orders completed within 10 minutes
category_summary = category_orders.groupby("category").agg(orders=("order_id", "count"),
    within_10=("delivery_minutes", lambda x: (x <= 10).sum())).reset_index()

# Calculate compliance percentage
category_summary["compliance"] = round(category_summary["within_10"] / category_summary["orders"] * 100, 2)

print(category_summary)
#two weakest categories are fruits & vegetables and Ice Cream & Frozen with 80% and 83% compliance respectively
weakest_categories = category_summary.nsmallest(2, "compliance")["category"]
# checking performance by cities for two weak categories

# Keep orders belonging to the two weakest categories
weak_orders = category_orders[category_orders["category"].isin(weakest_categories)]

# Calculate compliance separately for each city
city_split = weak_orders.groupby(["category", "city"]).agg(orders=("order_id", "count"),
                                                           within_10=("delivery_minutes", lambda x: (x <= 10).sum())).reset_index()

city_split["compliance"] = round(city_split["within_10"] / city_split["orders"] * 100, 2)
print(city_split)
#- Fruits & Vegetables: Bengaluru = 85.99%, Mumbai = 74.34%. The weakness is mainly concentrated in Mumbai.
#- Ice Cream & Frozen: Bengaluru = 81.89%, Mumbai = 84.23%. It remains relatively weak in both cities.
#checking evening (19-21 hr) versus other hours

# Divide orders into Evening and Other hours
weak_orders = weak_orders.copy()


weak_orders["time_group"] = weak_orders["order_ts"].dt.hour.between(19, 21).map({True: "Evening",False: "Other hours"})

# Calculate compliance for both time groups
time_split = weak_orders.groupby(["category", "time_group"]).agg(orders=("order_id", "count"),
    within_10=("delivery_minutes", lambda x: (x <= 10).sum())).reset_index()

time_split["compliance"] = round(time_split["within_10"] / time_split["orders"] * 100, 2)

print(time_split)
# Both categories perform considerably worse during Evening. Outside Evening, their compliance improves significantly.



#B4. Top 3 bottleneck patterns.
# Calculate the overall late rate
overall_late_rate = (
    (category_orders["delivery_minutes"] > 10).sum()/ len(category_orders))

# Calculate excess late orders for day-parts
daypart_sql["excess_late_orders"] = (daypart_sql["late_orders"] - daypart_sql["orders"] * overall_late_rate)

# Calculate excess late orders for clusters
cluster_sql["excess_late_orders"] = (cluster_sql["late_orders"] - cluster_sql["orders"] * overall_late_rate)

# Calculate orders, late orders and compliance for every city-category pair
city_category = category_orders.groupby(["city", "category"]).agg(
    orders=("order_id", "count"),
    late_orders=("delivery_minutes", lambda x: (x > 10).sum()),
    within_10=("delivery_minutes", lambda x: (x <= 10).sum())).reset_index()

city_category["compliance"] = round(city_category["within_10"] / city_category["orders"] * 100, 2)

# Calculate excess late orders for city-category pairs
city_category["excess_late_orders"] = (city_category["late_orders"] - city_category["orders"] * overall_late_rate)

# Select the biggest bottleneck from each family
top_bottlenecks = pd.concat([
    daypart_sql.nlargest(1, "excess_late_orders").assign(family="Day-part"),
    cluster_sql.nlargest(1, "excess_late_orders").assign(family="Cluster"),
    city_category.nlargest(1, "excess_late_orders").assign(family="City × Category")], ignore_index=True, sort=False)

# Rank the three bottlenecks
top_bottlenecks["rank"] = top_bottlenecks["excess_late_orders"].rank(ascending=False, method="dense")

print(top_bottlenecks[
    ["rank", "family", "city", "day_part", "cluster", "category",
     "orders", "late_orders", "compliance", "excess_late_orders"]
].sort_values("rank").to_string(index=False))

#Rank 1 – Evening
#Rank 2 – Whitefield, Bengaluru
#Rank 3 – Mumbai, Fruits & Vegetables


## B5. Evidence check
# Keep delivered orders only
delivered = orders[orders["status"] == "delivered"].copy()

# Identify day-parts

hour = delivered["order_ts"].dt.hour

delivered["day_part"] = pd.cut(hour,bins=[6, 10, 14, 18, 21, 23],
    labels=["Morning", "Midday", "Afternoon", "Evening", "Night"])

# Calculate gap, standard error and confidence interval
def check(segment, comparison, name):
    x = segment["delivery_minutes"]
    y = comparison["delivery_minutes"]

    gap = x.mean() - y.mean()
    se = (x.var() / len(x) + y.var() / len(y)) ** 0.5

    lower = gap - 1.96 * se
    upper = gap + 1.96 * se

    return [name, round(gap, 2), round(se, 2),round(lower, 2), round(upper, 2),lower <= 0 <= upper]


# Five comparisons
results = pd.DataFrame([
    check(delivered[delivered["day_part"] == "Evening"],
        delivered[delivered["day_part"].notna() & (delivered["day_part"] != "Evening")],
        "Evening vs Other day-parts"),
    check(delivered[delivered["cluster"] == "Whitefield"],
        delivered[delivered["cluster"] != "Whitefield"],
        "Whitefield vs Other clusters"),
    check(delivered[(delivered["city"] == "Mumbai") & (delivered["category"] == "Fruits & Vegetables")],
        delivered[(delivered["city"] == "Mumbai") & (delivered["category"] != "Fruits & Vegetables")],
        "Mumbai Fruits & Vegetables vs Other categories"),
    check(delivered[delivered["category"] == "Ice Cream & Frozen"],
        delivered[delivered["category"] == "Grocery & Staples"],
        "Ice Cream & Frozen vs Grocery (All hours)"),
    check(delivered[(delivered["category"] == "Ice Cream & Frozen") & ~hour.between(19, 21)],
        delivered[(delivered["category"] == "Grocery & Staples") & ~hour.between(19, 21)],
        "Ice Cream & Frozen vs Grocery (Outside Evening)")], columns=["comparison", "gap", "SE", "lower_CI", "upper_CI", "includes_zero"])

print(results)

connection.close()