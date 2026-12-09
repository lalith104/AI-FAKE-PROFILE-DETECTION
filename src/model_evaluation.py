
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix
)


def evaluate_model(model, X_test, y_test):

    y_pred = model.predict(X_test)

    y_prob = model.predict_proba(X_test)[:, 1]

    results = {
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred, zero_division=0),
        "Recall": recall_score(y_test, y_pred, zero_division=0),
        "F1 Score": f1_score(y_test, y_pred, zero_division=0),
        "ROC-AUC": roc_auc_score(y_test, y_prob)
    }

    return results


def print_evaluation_report(model, X_test, y_test):

    y_pred = model.predict(X_test)

    print("\n--- CLASSIFICATION REPORT ---")

    print(classification_report(
        y_test,
        y_pred,
        target_names=["Real Profile", "Fake Profile"],
        zero_division=0
    ))

    print("\n--- CONFUSION MATRIX ---")

    print(confusion_matrix(y_test, y_pred))

    y_prob = model.predict_proba(X_test)[:, 1]

    print("\n--- ROC-AUC SCORE ---")

    print(round(roc_auc_score(y_test, y_prob), 4))


def compare_models(trained_models, X_test, y_test):

    comparison = {}

    for name, model in trained_models.items():

        results = evaluate_model(model, X_test, y_test)

        comparison[name] = results

    comparison_df = pd.DataFrame(comparison).T

    print("\n--- MODEL COMPARISON ---")

    print(comparison_df.round(4))

    return comparison_df
