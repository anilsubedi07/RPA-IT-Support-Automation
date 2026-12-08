
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Location of the training dataset
DATA_PATH = Path(__file__).resolve().parent / "data" / "training_data.csv"

# Initial confidence threshold for human review
CONFIDENCE_THRESHOLD = 0.60


# Train the classification model
def train_model():
    data = pd.read_csv(DATA_PATH)

    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2)
        )),
        ("classifier", LogisticRegression(
            max_iter=1000,
            random_state=42
        ))
    ])

    model.fit(data["description"], data["category"])

    return model


# Initialize the trained model
model = train_model()


# Classify a new IT support ticket
def classify_ticket(description):

    if not isinstance(description, str) or not description.strip():
        raise ValueError("Ticket description cannot be empty.")

    category = model.predict([description])[0]

    probabilities = model.predict_proba([description])[0]

    confidence = float(max(probabilities))

    return {
        "category": category,
        "confidence": round(confidence * 100, 2),
        "requires_review": confidence < CONFIDENCE_THRESHOLD
    }


# Test the classification model
if __name__ == "__main__":

    test_tickets = [
        "My account is locked after several login attempts",
        "I forgot my Outlook password",
        "My authenticator verification code is not working",
        "Teams login screen keeps loading",
        "Someone accessed my account without permission",
        "My employee account has been disabled"
    ]

    print("=" * 60)
    print("IT SUPPORT TICKET CLASSIFICATION MODEL")
    print("=" * 60)

    for ticket in test_tickets:

        result = classify_ticket(ticket)

        print("\nTicket:", ticket)
        print("Category:", result["category"])
        print("Confidence:", result["confidence"], "%")
        print("Human Review:", result["requires_review"])
        print("-" * 60)
