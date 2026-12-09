# ProfileGuard AI – AI-Powered Fake Instagram Profile Detection

## Overview

ProfileGuard AI is a machine learning-based application designed to identify potentially fake Instagram profiles by analysing profile-related features.

The system uses a **Random Forest classifier** to predict whether a profile is real or fake. It integrates **SHAP (Explainable AI)** to explain important prediction indicators and **Google Gemini AI** to generate easy-to-understand analysis reports.

Users can register, log in, analyse profiles and view their previous predictions through a web-based dashboard.

## Project Objectives

- Detect potentially fake Instagram profiles using Machine Learning.
- Analyse profile characteristics and suspicious patterns.
- Train and compare multiple classification algorithms.
- Explain model predictions using SHAP.
- Generate AI-based analysis reports using Gemini.
- Provide secure email OTP-based user authentication.
- Store and display individual users' prediction history.

## Key Features

- **User Authentication:** Email registration, OTP verification and login.
- **Fake Profile Detection:** Predicts Real Profile or Fake Profile.
- **Machine Learning:** Compares Logistic Regression, Random Forest, Decision Tree and K-Nearest Neighbors.
- **Explainable AI:** Uses SHAP to identify important prediction indicators.
- **Generative AI Integration:** Uses Google Gemini to generate understandable profile analysis reports.
- **Prediction History:** Stores and displays previous predictions for logged-in users.
- **Web Dashboard:** Provides an interactive interface for profile analysis.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Model Explainability | SHAP |
| Generative AI | Google Gemini API |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Model Storage | Joblib |
| Development Tools | VS Code, Git, GitHub |

## Machine Learning Models

The following algorithms are trained and compared:

1. Logistic Regression
2. Random Forest
3. Decision Tree
4. K-Nearest Neighbors (KNN)

The Random Forest model is selected based on the evaluation results.

### Model Evaluation Results

| Model | Accuracy | F1 Score | ROC-AUC |
|---|---:|---:|---:|
| Logistic Regression | 94.22% | 94.12% | 98.62% |
| Random Forest | 98.38% | 98.36% | 99.93% |
| Decision Tree | 97.77% | 97.76% | 97.77% |
| KNN | 96.66% | 96.59% | 99.00% |

*These are results from the current train-test evaluation. Further validation is required before interpreting them as generalization performance.*

## Explainable AI and Generative AI

### SHAP
SHAP explains how individual profile features influence the model's prediction. It helps users understand the important indicators behind a classification.

### Google Gemini AI
Gemini receives the model prediction, confidence and SHAP explanation to generate a readable analysis report.

**Important:** Gemini explains the machine learning output. It does not replace or independently determine the model prediction.

## Project Structure

```text
AI-FAKE-PROFILE-DETECTION/
│
├── app/
│   ├── main.py
│   ├── auth.py
│   ├── email_service.py
│   ├── gemini_service.py
│   ├── static/
│   │   ├── script.js
│   │   └── style.css
│   └── templates/
│       └── index.html
│
├── data/
│   └── processed/
│       └── cleaned_profiles.csv
│
├── database/
│   └── db.py
│
├── models/
│   ├── best_model.pkl
│   └── scaler.pkl
│
├── src/
│   ├── explain.py
│   ├── train.py
│   ├── model_training.py
│   ├── model_evaluation.py
│   └── preprocessing.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-FAKE-PROFILE-DETECTION
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and configure the required email SMTP and Gemini API credentials.

Never upload API keys, email passwords or other secrets to GitHub.

### 5. Initialize the Database

```bash
python -m database.db
```

### 6. Train the Machine Learning Models

```bash
python -m src.train
```

### 7. Start the Application

```bash
uvicorn app.main:app --reload
```

Open the application:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Application Workflow

1. User registers using an email address.
2. Email OTP verification completes account registration.
3. User logs in to the application.
4. User enters Instagram profile features.
5. Random Forest predicts whether the profile is real or fake.
6. SHAP explains the important prediction indicators.
7. Gemini generates a readable analysis report.
8. The prediction is saved in the database.
9. User can view previous predictions in Prediction History.

## Future Scope

- Evaluate model performance on additional independent datasets.
- Explore additional profile analysis techniques.
- Improve prediction monitoring and reporting.
- Extend the application with additional explainability visualizations.

## Disclaimer

ProfileGuard AI provides machine learning-based estimates using the supplied profile features. A prediction is not definitive proof that an Instagram account is genuine or fake.

## Author

**Neredukomma Lalith**

B.Tech – Computer Science and Engineering (Artificial Intelligence)


