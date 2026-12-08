
from automation import (
    process_ticket,
    validate_employee,
    check_duplicate,
    determine_priority
)

from classifier import classify_ticket

from guards import (
    apply_guards,
    can_close_ticket,
    check_security_risk
)


# Test 01: Valid employee
def test_valid_employee():
    employee = validate_employee("EMP1001")
    assert employee is not None
    assert employee["employee_name"] == "James Smith"


# Test 02: Invalid employee
def test_invalid_employee():
    result = process_ticket(
        "EMP9999",
        "Outlook",
        "I forgot my password."
    )
    assert result["status"] == "Rejected"
    assert result["reason"] == "Invalid employee ID."


# Test 03: Missing information
def test_missing_information():
    result = process_ticket("", "Outlook", "")
    assert result["status"] == "Rejected"


# Test 04: Unsupported application
def test_unsupported_application():
    result = process_ticket(
        "EMP1001",
        "Unknown App",
        "Cannot login."
    )
    assert result["status"] == "Rejected"


# Test 05: Duplicate ticket
def test_duplicate_ticket():
    result = check_duplicate(
        "EMP1005",
        "Outlook",
        "Account locked after failed login attempts"
    )
    assert result == "TKT005"


# Test 06: Account lockout classification
def test_account_lockout():
    result = classify_ticket(
        "My account is locked and I cannot access Outlook."
    )
    assert result["category"] == "Account Lockout"


# Test 07: Confidence score range
def test_confidence_range():
    result = classify_ticket("I cannot sign in.")
    assert 0 <= result["confidence"] <= 100


# Test 08: Security keyword detection
def test_security_detection():
    assert check_security_risk(
        "My account has been compromised."
    ) is True


# Test 09: Security incident priority
def test_security_priority():
    assert determine_priority(
        "Security Incident", "Active"
    ) == "High"


# Test 10: Locked account protection
def test_locked_account_guard():
    ticket = process_ticket(
        "EMP1001",
        "Outlook",
        "My account is locked and I cannot access Outlook."
    )

    result = apply_guards(ticket)

    assert result["requires_review"] is True
    assert result["account_change_allowed"] is False
    assert result["status"] == "Pending Review"


# Test 11: Low confidence protection
def test_low_confidence_guard():
    ticket = {
        "description": "Cannot login.",
        "category": "Login Issue",
        "account_status": "Active",
        "confidence": 35.0,
        "status": "Recommendation Ready"
    }

    result = apply_guards(ticket)

    assert result["requires_review"] is True
    assert result["status"] == "Pending Review"


# Test 12: Security escalation
def test_security_escalation():
    ticket = {
        "description": "My account has been compromised.",
        "category": "Login Issue",
        "account_status": "Active",
        "confidence": 80.0,
        "status": "Recommendation Ready"
    }

    result = apply_guards(ticket)

    assert result["status"] == "Security Escalation"
    assert result["priority"] == "High"
    assert result["requires_review"] is True


# Test 13: Closure without approval
def test_unauthorized_closure():
    ticket = {"status": "Pending Review"}

    assert can_close_ticket(
        ticket,
        human_approved=False,
        resolution_confirmed=False
    ) is False


# Test 14: Closure with approval
def test_authorized_closure():
    ticket = {"status": "Pending Review"}

    assert can_close_ticket(
        ticket,
        human_approved=True,
        resolution_confirmed=True
    ) is True


# Test 15: Missing security clearance
def test_missing_security_clearance():
    ticket = {"status": "Security Escalation"}

    assert can_close_ticket(
        ticket,
        human_approved=True,
        resolution_confirmed=True,
        security_cleared=False
    ) is False


# Test 16: Approved security closure
def test_approved_security_closure():
    ticket = {"status": "Security Escalation"}

    assert can_close_ticket(
        ticket,
        human_approved=True,
        resolution_confirmed=True,
        security_cleared=True
    ) is True


# Test 17: Emergency shutdown
def test_emergency_shutdown():
    result = apply_guards(
        {"status": "Pending Review"},
        automation_enabled=False
    )

    assert result["status"] == "Automation Disabled"
    assert result["account_change_allowed"] is False


# Test 18: Closure during shutdown
def test_closure_during_shutdown():
    ticket = {"status": "Pending Review"}

    assert can_close_ticket(
        ticket,
        human_approved=True,
        resolution_confirmed=True,
        automation_enabled=False
    ) is False
