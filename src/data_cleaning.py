import pandas as pd

def clean_dataset(df):

    print("Original dataset shape:", df.shape)

    # Remove exact duplicate records
    df = df.drop_duplicates().copy()

    print("Dataset shape after removing duplicates:", df.shape)

    # Check missing values
    print("Missing values:", df.isnull().sum().sum())

    return df
if __name__ == "__main__":

    from pathlib import Path

    project_root = Path(__file__).resolve().parent.parent

    data_path = project_root / "data" / "raw" / "Instagram_fake_profile_dataset.csv"

    df = pd.read_csv(data_path)

    cleaned_df = clean_dataset(df)
    output_path = project_root / "data" / "processed" / "cleaned_profiles.csv"
    cleaned_df.to_csv(output_path, index=False)

    print("Cleaned dataset saved to:", output_path)
    print("\n--- CLEANED DATASET PREVIEW ---")
    print(cleaned_df.head())

    print("\n--- TARGET DISTRIBUTION ---")
    print(cleaned_df["fake"].value_counts())

    print("\n--- DUPLICATE CHECK ---")
    print(cleaned_df.duplicated().sum())
    print("Final dataset shape:", cleaned_df.shape)