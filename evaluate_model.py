
from pathlib import Path

import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Load training dataset
DATA_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "training_data.csv"
)

df = pd.read_csv(DATA_PATH)

# Input and target variables
X = df["description"]
y = df["category"]

# Split data into 70% training and 30% testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

# Create machine learning model
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", LogisticRegression(max_iter=1000))
])

# Train the model
model.fit(X_train, y_train)

# Predict categories for unseen test records
y_pred = model.predict(X_test)

# Calculate accuracy
accuracy = accuracy_score(y_test, y_pred)

print("=" * 65)
print("IT SUPPORT TICKET CLASSIFICATION - MODEL EVALUATION")
print("=" * 65)

print("Total records:", len(df))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print(f"Model accuracy: {accuracy * 100:.2f}%")

print("\nCLASSIFICATION REPORT")
print(classification_report(
    y_test,
    y_pred,
    zero_division=0
))

# Confusion matrix
labels = sorted(y.unique())

matrix = confusion_matrix(
    y_test,
    y_pred,
    labels=labels
)

matrix_df = pd.DataFrame(
    matrix,
    index=labels,
    columns=labels
)

print("\nCONFUSION MATRIX")
print(matrix_df.to_string())

# Actual and predicted categories
results = pd.DataFrame({
    "description": X_test.values,
    "actual_category": y_test.values,
    "predicted_category": y_pred
})

results["correct_prediction"] = (
    results["actual_category"]
    == results["predicted_category"]
)

print("\nDETAILED PREDICTIONS")
print(results.to_string(index=False))

# Save evaluation results
results.to_csv(
    DATA_PATH.parent / "model_evaluation.csv",
    index=False
)

print("\nEvaluation results saved successfully.")
print("=" * 65)
