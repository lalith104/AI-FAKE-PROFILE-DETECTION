
import joblib
import pandas as pd
from pathlib import Path


def load_model():

    project_root = Path(__file__).resolve().parent.parent

    model_path = project_root / "models" / "best_model.pkl"
    scaler_path = project_root / "models" / "scaler.pkl"

    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)

    print("Model and scaler loaded successfully!")

    return model, scaler


def predict_profile(model, scaler, profile_data):

    profile_df = pd.DataFrame([profile_data])

    profile_scaled = scaler.transform(profile_df)

    prediction = model.predict(profile_scaled)

    if prediction[0] == 1:
        result = "Fake Profile"
    else:
        result = "Real Profile"

    print("Prediction:", result)

    return result
if __name__ == "__main__":

    model, scaler = load_model()

    sample_profile = {
        "profile pic": 1,
        "nums/length username": 0.25,
        "fullname words": 2,
        "nums/length fullname": 0.0,
        "name==username": 0,
        "description length": 50,
        "external URL": 0,
        "private": 0,
        "#posts": 20,
        "#followers": 500,
        "#follows": 300
    }

    predict_profile(model, scaler, sample_profile)
    print("\n--- SECOND PROFILE TEST ---")
    sample_profile = {
        "profile pic": 1,
        "nums/length username": 0.0,
        "fullname words": 1,
         "nums/length fullname": 0.0,
        "name==username": 0,
        "description length": 23,
        "external URL": 0,
        "private": 0,
        "#posts": 5,
        "#followers": 1087,
        "#follows": 576
     }

    predict_profile(model, scaler, sample_profile)
    print("\n--- THIRD PROFILE TEST (FAKE SAMPLE) ---")

    fake_sample = {
        "profile pic": 0,
        "nums/length username": 0.8,
        "fullname words": 1,
        "nums/length fullname": 0.5,
        "name==username": 1,
        "description length": 5,
        "external URL": 0,
        "private": 0,
        "#posts": 2,
        "#followers": 10,
        "#follows": 1500
    }

    predict_profile(model, scaler, fake_sample)