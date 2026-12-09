import pandas as pd


def validate_dataset(df):
    if df.empty:
        raise ValueError("Dataset is empty.")

    if df.isnull().all().any():
        raise ValueError("Dataset contains completely empty columns.")

    if df.columns.duplicated().any():
        raise ValueError("Dataset contains duplicate column names.")

    print("Dataset validation successful!")
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    return True