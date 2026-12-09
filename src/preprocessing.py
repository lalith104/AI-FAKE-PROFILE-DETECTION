import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
def separate_features_target(df):

    X = df.drop(columns=["fake"])
    y = df["fake"]

    print("Features shape:", X.shape)
    print("Target shape:", y.shape)

    return X, y
def split_dataset(X, y):

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    print("Training features:", X_train.shape)
    print("Testing features:", X_test.shape)
    print("Training target:", y_train.shape)
    print("Testing target:", y_test.shape)

    return X_train, X_test, y_train, y_test
def scale_features(X_train, X_test):

    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(X_train)

    X_test_scaled = scaler.transform(X_test)

    print("Feature scaling completed!")

    return X_train_scaled, X_test_scaled, scaler
def prepare_data(df):

    X, y = separate_features_target(df)

    X_train, X_test, y_train, y_test = split_dataset(X, y)

    X_train_scaled, X_test_scaled, scaler = scale_features(
        X_train, X_test
    )

    return X_train_scaled, X_test_scaled, y_train, y_test, scaler
if __name__ == "__main__":

    from pathlib import Path

    project_root = Path(__file__).resolve().parent.parent

    data_path = project_root / "data" / "processed" / "cleaned_profiles.csv"

    df = pd.read_csv(data_path)

    X_train, X_test, y_train, y_test, scaler = prepare_data(df)

    print("\n--- PREPROCESSING SUMMARY ---")
    print("Training samples:", len(X_train))
    print("Testing samples:", len(X_test))
    print("Number of features:", X_train.shape[1])