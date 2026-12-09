
import pandas as pd
import joblib
from pathlib import Path
from src.preprocessing import prepare_data
from src.model_training import get_models, train_models, save_model
from src.model_evaluation import compare_models, print_evaluation_report


def load_data():

    project_root = Path(__file__).resolve().parent.parent

    data_path = project_root / "data" / "processed" / "cleaned_profiles.csv"

    df = pd.read_csv(data_path)

    print("Dataset loaded successfully!")
    print("Dataset shape:", df.shape)

    return df


def main():

    df = load_data()

    X_train, X_test, y_train, y_test, scaler = prepare_data(df)

    models = get_models()

    trained_models = train_models(
        models,
        X_train,
        y_train
    )

    comparison_df = compare_models(
        trained_models,
        X_test,
        y_test
    )

    best_model_name = comparison_df["F1 Score"].idxmax()

    best_model = trained_models[best_model_name]

    print("\nBest Model:", best_model_name)

    print_evaluation_report(
        best_model,
        X_test,
        y_test
    )

    project_root = Path(__file__).resolve().parent.parent

    model_path = project_root / "models" / "best_model.pkl"

    save_model(best_model, model_path)

    scaler_path = project_root / "models" / "scaler.pkl"

    joblib.dump(scaler, scaler_path)

    print("Scaler saved successfully!")
    print("Scaler location:", scaler_path)

    print("\nModel training and evaluation completed!")


if __name__ == "__main__":
    main()
