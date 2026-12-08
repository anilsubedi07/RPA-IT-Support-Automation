
from pathlib import Path

import pandas as pd

from classifier import classify_ticket


# Dataset locations
DATA_DIR = Path(__file__).resolve().parent / "data"

EMPLOYEES_FILE = DATA_DIR / "employees.csv"
TICKETS_FILE = DATA_DIR / "tickets.csv"


# Load employee and ticket data
def load_data():
    employees = pd.read_csv(EMPLOYEES_FILE)
    tickets = pd.read_csv(TICKETS_FILE)

    return employees, tickets


# Validate employee ID
def validate_employee(employee_id):
    employees, _ = load_data()

    employee_id = employee_id.strip().upper()

    result = employees[
        employees["employee_id"] == employee_id
    ]

    if result.empty:
        return None

    return result.iloc[0].to_dict()


# Check for duplicate open tickets
def check_duplicate(employee_id, application, description):
    _, tickets = load_data()

    duplicates = tickets[
        (tickets["employee_id"] == employee_id)
        & (
            tickets["application"].str.lower()
            == application.lower()
        )
        & (
            tickets["description"].str.strip().str.lower()
            == description.strip().lower()
        )
        & (
            tickets["status"].isin(
                ["Open", "Pending Review"]
            )
        )
    ]

    if not duplicates.empty:
        return duplicates.iloc[0]["ticket_id"]

    return None


# Determine ticket priority
def determine_priority(category, account_status):

    if category == "Security Incident":
        return "High"

    if account_status == "Disabled":
        return "High"

    if category == "Account Access":
        return "High"

    return "Medium"


# Generate recommended action
def recommend_action(category):

    actions = {
        "Account Lockout":
            "Verify employee identity and request authorized account unlock.",

        "Password Reset":
            "Guide employee through the approved password reset process.",

        "MFA Issue":
            "Review authentication settings and verify employee identity.",

        "Login Issue":
            "Check application connectivity and provide safe troubleshooting steps.",

        "Security Incident":
            "Escalate immediately to the security team.",

        "Account Access":
            "Request authorized administrator review of account permissions."
    }

    return actions.get(
        category,
        "Refer ticket to IT support for manual investigation."
    )


# Main automation function
def process_ticket(employee_id, application, description):

    employee_id = employee_id.strip().upper()
    application = application.strip()
    description = description.strip()

    # Validate required fields
    if not employee_id or not application or not description:
        return {
            "status": "Rejected",
            "reason": "Required information is missing."
        }

    if application not in ["Outlook", "Teams"]:
        return {
            "status": "Rejected",
            "reason": "Unsupported application."
        }

    # Validate employee
    employee = validate_employee(employee_id)

    if employee is None:
        return {
            "status": "Rejected",
            "reason": "Invalid employee ID."
        }

    # Check duplicate ticket
    duplicate = check_duplicate(
        employee_id,
        application,
        description
    )

    if duplicate:
        return {
            "status": "Duplicate",
            "existing_ticket": duplicate,
            "reason": "An identical open ticket already exists."
        }

    # Classify ticket using machine learning
    prediction = classify_ticket(description)

    category = prediction["category"]
    confidence = prediction["confidence"]

    account_status = employee["account_status"]

    # Determine priority
    priority = determine_priority(
        category,
        account_status
    )

    # Generate recommendation
    action = recommend_action(category)

    # Initial human review decision
    requires_review = (
        prediction["requires_review"]
        or account_status != "Active"
        or category != "Login Issue"
    )

    if requires_review:
        status = "Pending Review"
    else:
        status = "Recommendation Ready"

    return {
        "employee_id": employee_id,
        "employee_name": employee["employee_name"],
        "department": employee["department"],
        "account_status": account_status,
        "application": application,
        "description": description,
        "category": category,
        "confidence": confidence,
        "priority": priority,
        "recommended_action": action,
        "requires_review": requires_review,
        "status": status
    }


# Test automation
if __name__ == "__main__":

    result = process_ticket(
        "EMP1001",
        "Outlook",
        "My account is locked and I cannot access Outlook."
    )

    print("=" * 60)
    print("IT SUPPORT TICKET AUTOMATION SYSTEM")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("=" * 60)
