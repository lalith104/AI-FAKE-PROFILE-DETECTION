import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "Instagram_fake_profile_dataset.csv"

df = pd.read_csv(DATA_PATH)

print("\n--- DATASET SHAPE ---")
print(df.shape)

print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())

print("\n--- DATA TYPES ---")
print(df.dtypes)

print("\n--- FIRST 5 ROWS ---")
print(df.head())

print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

print("\n--- DUPLICATE ROWS ---")


print("\n--- TARGET DISTRIBUTION ---")
print(df["fake"].value_counts())

print("\n--- TARGET PERCENTAGES ---")
print(df["fake"].value_counts(normalize=True) * 100)


print("\n--- DUPLICATE RECORDS ---")

duplicates = df[df.duplicated(keep=False)]

print("Total duplicate records:", len(duplicates))

print("\nFirst 10 duplicate records:")
print(duplicates.head(10))


duplicate_groups = (
    df.groupby(list(df.columns.drop("fake")))["fake"]
    .nunique()
)

conflicts = duplicate_groups[duplicate_groups > 1]

print("\n--- DUPLICATE LABEL CONFLICTS ---")
print("Conflicting feature groups:", len(conflicts))


print("\n--- DATASET INFORMATION ---")
df.info()

print("\n--- NUMERICAL SUMMARY ---")
print(df.describe().T)


print("\n--- COLUMN DATA TYPES ---")

for column in df.columns:
    print(f"{column}: {df[column].dtype}")


binary_columns = [
    "profile pic",
    "name==username",
    "external URL",
    "private",
    "fake"
]

print("\n--- BINARY FEATURE VALUES ---")

for column in binary_columns:
    print(column, ":", sorted(df[column].unique()))



numerical_columns = [
    "nums/length username",
    "fullname words",
    "nums/length fullname",
    "description length",
    "#posts",
    "#followers",
    "#follows"
]

print("\n--- NUMERICAL FEATURE RANGES ---")

for column in numerical_columns:
    print(f"\n{column}")
    print("Minimum:", df[column].min())
    print("Maximum:", df[column].max())
    print("Mean:", round(df[column].mean(), 2))
    print("Median:", df[column].median())