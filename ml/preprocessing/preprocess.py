import pandas as pd

df = pd.read_csv("../data/cloud_cost_data.csv")
df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce"
)
print(df["timestamp"].isnull().sum())
print(df.isnull().sum())
numeric_columns = df.select_dtypes(
    include=["int64", "float64"]
).columns

df[numeric_columns] = df[numeric_columns].fillna(
    df[numeric_columns].median()
)
categorical_columns = df.select_dtypes(
    include=["object"]
).columns

for col in categorical_columns:
    df[col] = df[col].fillna(df[col].mode()[0])
print("Duplicates before:", df.duplicated().sum())

df = df.drop_duplicates()

print("Duplicates after:", df.duplicated().sum())
print("Negative costs:", (df["daily_cost"] < 0).sum())
print("Negative usage:", (df["usage_hours"] < 0).sum())
print("Negative storage:", (df["storage_gb"] < 0).sum())
