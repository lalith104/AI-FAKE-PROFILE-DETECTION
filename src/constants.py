TARGET_COLUMN = "fake"

CLASS_LABELS = {
    0: "Real Profile",
    1: "Fake Profile"
}

SUPPORTED_MODELS = [
    "Logistic Regression",
    "Random Forest",
    "Decision Tree",
    "K-Nearest Neighbors"
]

print("Target column:", TARGET_COLUMN)
print("Class labels:", CLASS_LABELS)
print("Supported models:", SUPPORTED_MODELS)