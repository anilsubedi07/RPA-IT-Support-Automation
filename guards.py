
import re

# G01: Emergency automation switch
AUTOMATION_ENABLED = True

# G04: Minimum model confidence percentage
MIN_CONFIDENCE = 60.0

# Security indicators
SECURITY_KEYWORDS = [
    "phishing",
    "hacked",
    "compromised",
    "unauthorized",
    "suspicious",
    "stolen",
    "unknown device",
    "without permission",
    "unexpected authentication"
]


def check_security_risk(description):

    description = description.lower()

    return any(
        re.search(r"\b" + re.escape(keyword) + r"\b", description)
        for keyword in SECURITY_KEYWORDS
    )


def apply_guards(ticket, automation_enabled=None):

    result = ticket.copy()

    if automation_enabled is None:
        automation_enabled = AUTOMATION_ENABLED

    result["guard_flags"] = []
    result["account_change_allowed"] = False

    # G01: Emergency off switch
    if not automation_enabled:
        result["status"] = "Automation Disabled"
        result["requires_review"] = True
        result["guard_flags"].append(
            "G01: Automation is disabled."
        )
        return result

    # Preserve rejected and duplicate tickets
    if result.get("status") in ["Rejected", "Duplicate"]:
        return result

    description = result.get("description", "")
    category = result.get("category", "")
    account_status = result.get("account_status", "")
    confidence = result.get("confidence", 0)

    # G02: Security incident escalation
    if (
        check_security_risk(description)
        or category == "Security Incident"
    ):
        result["priority"] = "High"
        result["status"] = "Security Escalation"
        result["requires_review"] = True
        result["recommended_action"] = (
            "Escalate immediately to the security team."
        )
        result["guard_flags"].append(
            "G02: Potential security incident detected."
        )

    # G03: Protect locked and disabled accounts
    if account_status != "Active":

        result["requires_review"] = True

        if result["status"] != "Security Escalation":
            result["status"] = "Pending Review"
            result["recommended_action"] = (
                "Verify identity and request authorized "
                "administrator review of the account."
            )

        result["guard_flags"].append(
            "G03: Account is not active. "
            "Administrator review required."
        )

    # G04: Low confidence protection
    if confidence < MIN_CONFIDENCE:

        result["requires_review"] = True

        if result["status"] != "Security Escalation":
            result["status"] = "Pending Review"

        result["guard_flags"].append(
            "G04: Model confidence is below 60%."
        )

    # G05: No real account changes in this prototype
    result["account_change_allowed"] = False

    result["guard_flags"].append(
        "G05: Automated account changes are prohibited."
    )

    return result


# G06: Simulated ticket closure protection
def can_close_ticket(
    ticket,
    human_approved=False,
    resolution_confirmed=False,
    security_cleared=False,
    automation_enabled=None
):

    if automation_enabled is None:
        automation_enabled = AUTOMATION_ENABLED

    if not automation_enabled:
        return False

    if ticket.get("status") not in [
        "Pending Review",
        "Recommendation Ready",
        "Security Escalation"
    ]:
        return False

    if ticket.get("status") == "Security Escalation":
        if security_cleared is not True:
            return False

    if human_approved is not True:
        return False

    if resolution_confirmed is not True:
        return False

    return True


# Test the safety guards
if __name__ == "__main__":

    from automation import process_ticket

    ticket = process_ticket(
        "EMP1001",
        "Outlook",
        "My account is locked and I cannot access Outlook."
    )

    result = apply_guards(ticket)

    print("=" * 60)
    print("SAFETY GUARD TEST")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("\nTICKET CLOSURE TEST")

    print(
        "Closure without approval:",
        can_close_ticket(result, False, False)
    )

    print(
        "Closure with approval and confirmation:",
        can_close_ticket(result, True, True)
    )

    print("\nEMERGENCY SWITCH TEST")

    disabled_result = apply_guards(
        ticket,
        automation_enabled=False
    )

    print("Status:", disabled_result["status"])

    print("=" * 60)
