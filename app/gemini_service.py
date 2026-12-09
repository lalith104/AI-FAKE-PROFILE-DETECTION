
import os
import json

from dotenv import load_dotenv
from google import genai


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = None

if GEMINI_API_KEY:
    client = genai.Client(api_key=GEMINI_API_KEY)


def generate_profile_analysis(prediction, confidence, explanation):

    if client is None:
        raise RuntimeError("Gemini API configuration is missing.")

    # Read the actual SHAP dictionary keys.
    # Preserve all values to four decimal places.
    shap_records = []

    for item in explanation:

        shap_value = float(item["shap_value"])

        shap_records.append({
            "feature": str(item["feature"]),
            "contribution": f"{shap_value:.4f}",
            "impact": str(item["impact"])
        })

    shap_data = json.dumps(
        shap_records,
        indent=2,
        ensure_ascii=False
    )

    prompt = f"""
You are ProfileGuard AI, an assistant that explains
machine learning results for Instagram fake-profile detection.

MACHINE LEARNING RESULTS:

Prediction: {prediction}
Confidence: {confidence}%

EXACT SHAP DATA:
{shap_data}

STRICT RULES:

1. Never change the supplied machine learning prediction.
2. Never change the supplied confidence.
3. Copy every feature name exactly.
4. Copy every SHAP contribution exactly, including trailing zeros.
5. Preserve every supplied impact description exactly.
6. Do not round, shorten, or invent numerical values.
7. Explain only what the supplied features and contributions support.
8. Do not assume that an account has genuine followers,
   a human profile picture, real activity, or a genuine identity.
9. Do not claim that one feature independently proves an account
   is real or fake.
10. Give general online safety recommendations.
11. Clearly state that model predictions are estimates,
    not absolute proof of account authenticity.

REPORT FORMAT:

# ProfileGuard AI: Profile Analysis Report

## 1. Prediction Overview
Explain the prediction and confidence.

## 2. Important Indicators
Explain the strongest positive and negative SHAP contributions.

## 3. Understanding SHAP Contributions
List all supplied features exactly once.
Include their exact SHAP values and impact descriptions.

## 4. Practical Safety Recommendations
Provide relevant general safety advice.

Use simple, clear and professional English.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text
