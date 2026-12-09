
import joblib
import shap
import pandas as pd

from pathlib import Path


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = PROJECT_ROOT / "models" / "best_model.pkl"
SCALER_PATH = PROJECT_ROOT / "models" / "scaler.pkl"


# Model input features in the training order
FEATURE_COLUMNS = [
    "profile pic",
    "nums/length username",
    "fullname words",
    "nums/length fullname",
    "name==username",
    "description length",
    "external URL",
    "private",
    "#posts",
    "#followers",
    "#follows"
]


def load_explainer():

    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    explainer = shap.TreeExplainer(model)

    return model, scaler, explainer


def explain_profile(profile_data):

    model, scaler, explainer = load_explainer()

    profile_df = pd.DataFrame(
        [[profile_data[field] for field in FEATURE_COLUMNS]],
        columns=FEATURE_COLUMNS
    )

    profile_scaled = scaler.transform(profile_df)

    shap_values = explainer.shap_values(profile_scaled)

    if isinstance(shap_values, list):
        fake_shap_values = shap_values[1][0]

    elif shap_values.ndim == 3:
        fake_shap_values = shap_values[0, :, 1]

    else:
        fake_shap_values = shap_values[0]

    explanation = []

    for feature, value in zip(FEATURE_COLUMNS, fake_shap_values):

        explanation.append({
            "feature": feature,
            "shap_value": round(float(value), 4),
            "impact": (
                "Increases fake prediction"
                if value > 0
                else "Decreases fake prediction"
            )
        })

    explanation.sort(
        key=lambda item: abs(item["shap_value"]),
        reverse=True
    )

    return explanation[:5]
