
import streamlit as st
import pandas as pd

from datetime import datetime, timezone
from uuid import uuid4

from automation import process_ticket, load_data
from guards import apply_guards, can_close_ticket, check_security_risk


# Page configuration
st.set_page_config(
    page_title="IT Support Ticket Automation",
    page_icon="💻",
    layout="wide"
)


# Initialize session data
if "current_ticket" not in st.session_state:
    st.session_state.current_ticket = None

if "ticket_history" not in st.session_state:
    st.session_state.ticket_history = []

if "audit_log" not in st.session_state:
    st.session_state.audit_log = []


# Record audit events
def log_event(event, ticket_id, details):

    st.session_state.audit_log.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "ticket_id": ticket_id,
        "event": event,
        "details": details
    })


# Sidebar
st.sidebar.title("IT Support Automation")

st.sidebar.caption(
    "BUAN 6385 - RPA Final Individual Project"
)

automation_enabled = st.sidebar.toggle(
    "Enable Automation",
    value=True
)

if automation_enabled:
    st.sidebar.success("Automation is active")
else:
    st.sidebar.error("Automation is disabled")


page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Submit Ticket",
        "Ticket History",
        "Audit Log",
        "About System"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Classroom prototype using fictional employee data. "
    "No real accounts are modified."
)


# DASHBOARD
if page == "Dashboard":

    st.title("IT Support Ticket Automation System")

    st.write(
        "Automated ticket classification, safety validation "
        "and human-in-the-loop review."
    )

    employees, historical_tickets = load_data()

    history = st.session_state.ticket_history

    pending = sum(
        ticket.get("status") == "Pending Review"
        for ticket in history
    )

    escalated = sum(
        ticket.get("status") == "Security Escalation"
        for ticket in history
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Sample Employees", len(employees))
    col2.metric("New Requests", len(history))
    col3.metric("Pending Review", pending)
    col4.metric("Security Escalations", escalated)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Historical Ticket Categories")

        st.bar_chart(
            historical_tickets["category"].value_counts()
        )

    with col2:

        st.subheader("Historical Ticket Status")

        st.bar_chart(
            historical_tickets["status"].value_counts()
        )

    st.subheader("Automation Architecture")

    st.markdown(
        "**Trigger → Data → Decide → Guard → Act → Observe**"
    )

    st.info(
        "Sensitive and uncertain tickets require human review."
    )


# SUBMIT TICKET
elif page == "Submit Ticket":

    st.title("Submit IT Support Ticket")

    with st.form("ticket_form"):

        employee_id = st.text_input(
            "Employee ID",
            placeholder="EMP1001"
        )

        application = st.selectbox(
            "Application",
            ["Outlook", "Teams"]
        )

        description = st.text_area(
            "Describe your issue",
            placeholder="Explain your IT support problem..."
        )

        submitted = st.form_submit_button(
            "Analyze Ticket",
            type="primary"
        )

    if submitted:

        ticket_id = "NEW-" + uuid4().hex[:8].upper()

        # G01: Stop before processing
        if not automation_enabled:

            result = {
                "status": "Automation Disabled",
                "reason": "Automation has been turned off."
            }

        else:

            try:

                result = process_ticket(
                    employee_id,
                    application,
                    description
                )

                # Do not let duplicate detection hide
                # potential security incidents.
                if (
                    result.get("status") == "Duplicate"
                    and check_security_risk(description)
                ):
                    result["security_alert"] = (
                        "Potential security incident in "
                        "duplicate ticket. Notify security."
                    )

                # Check newly submitted session tickets
                if result.get("status") not in [
                    "Rejected",
                    "Duplicate"
                ]:

                    for old in st.session_state.ticket_history:

                        same_ticket = (
                            old.get("employee_id") ==
                            employee_id.strip().upper()
                            and old.get("application") ==
                            application
                            and old.get("description", "")
                            .strip().lower() ==
                            description.strip().lower()
                        )

                        if same_ticket and old.get("status") in [
                            "Pending Review",
                            "Recommendation Ready",
                            "Security Escalation"
                        ]:

                            result = {
                                "status": "Duplicate",
                                "existing_ticket":
                                    old["ticket_id"],
                                "reason":
                                    "An identical active ticket exists."
                            }

                            if check_security_risk(description):
                                result["security_alert"] = (
                                    "Notify security about this "
                                    "duplicate security report."
                                )

                            break

                result = apply_guards(
                    result,
                    automation_enabled=automation_enabled
                )

            except Exception:

                result = {
                    "status": "Processing Error",
                    "reason": (
                        "Processing failed. "
                        "Manual IT support is required."
                    )
                }

        result["ticket_id"] = ticket_id
        result["account_change_allowed"] = False

        st.session_state.current_ticket = result

        st.session_state.ticket_history.append(
            result.copy()
        )

        log_event(
            "Ticket Submission",
            ticket_id,
            result["status"]
        )

        if result.get("security_alert"):
            log_event(
                "Security Alert",
                ticket_id,
                result["security_alert"]
            )

    # Display current ticket
    ticket = st.session_state.current_ticket

    if ticket:

        st.divider()
        st.subheader("Ticket Analysis Result")

        status = ticket["status"]

        st.write("Ticket ID:", ticket["ticket_id"])

        if ticket.get("security_alert"):
            st.error(ticket["security_alert"])

        if status in [
            "Rejected",
            "Duplicate",
            "Automation Disabled",
            "Processing Error"
        ]:

            st.warning(status)
            st.write(ticket.get("reason", ""))

            if ticket.get("existing_ticket"):
                st.write(
                    "Existing ticket:",
                    ticket["existing_ticket"]
                )

        else:

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Category",
                ticket.get("category", "N/A")
            )

            col2.metric(
                "Confidence",
                f"{ticket.get('confidence', 0)}%"
            )

            col3.metric(
                "Priority",
                ticket.get("priority", "N/A")
            )

            st.write(
                "Employee:",
                ticket.get("employee_name", "")
            )

            st.write(
                "Department:",
                ticket.get("department", "")
            )

            st.write(
                "Account Status:",
                ticket.get("account_status", "")
            )

            st.write("Ticket Status:", status)

            st.subheader("Recommended Action")

            st.info(
                ticket.get("recommended_action", "")
            )

            st.subheader("Safety Guard Results")

            for flag in ticket.get("guard_flags", []):
                st.warning(flag)

            st.write(
                "Automated account changes allowed: False"
            )

            # Human review simulation
            if status in [
                "Pending Review",
                "Recommendation Ready",
                "Security Escalation"
            ]:

                st.divider()
                st.subheader("Human Review Simulation")

                st.caption(
                    "Demo only. These controls simulate "
                    "an authorized technician."
                )

                ticket_id = ticket["ticket_id"]

                approved = st.checkbox(
                    "Technician approval completed",
                    key=f"approve_{ticket_id}"
                )

                confirmed = st.checkbox(
                    "Employee confirmed issue resolution",
                    key=f"confirm_{ticket_id}"
                )

                security_cleared = False

                if status == "Security Escalation":

                    security_cleared = st.checkbox(
                        "Security team cleared the incident",
                        key=f"security_{ticket_id}"
                    )

                if st.button(
                    "Close Ticket",
                    disabled=not automation_enabled
                ):

                    allowed = can_close_ticket(
                        ticket,
                        human_approved=approved,
                        resolution_confirmed=confirmed,
                        security_cleared=security_cleared,
                        automation_enabled=automation_enabled
                    )

                    if allowed:

                        ticket["status"] = "Resolved"

                        for old in st.session_state.ticket_history:

                            if old["ticket_id"] == ticket_id:
                                old["status"] = "Resolved"

                        log_event(
                            "Ticket Closed",
                            ticket_id,
                            "Simulated approval and "
                            "resolution confirmed."
                        )

                        st.rerun()

                    else:

                        log_event(
                            "Closure Blocked",
                            ticket_id,
                            "Required approval or "
                            "confirmation is missing."
                        )

                        st.error(
                            "Ticket closure blocked. "
                            "Complete all required approvals."
                        )

            elif status == "Resolved":

                st.success(
                    "Ticket successfully closed in simulation."
                )


# TICKET HISTORY
elif page == "Ticket History":

    st.title("Ticket History")

    st.subheader("Newly Submitted Requests")

    if st.session_state.ticket_history:

        st.dataframe(
            pd.DataFrame(
                st.session_state.ticket_history
            ),
            use_container_width=True
        )

    else:

        st.info("No new tickets submitted yet.")

    st.subheader("Sample Historical Tickets")

    _, historical_tickets = load_data()

    st.dataframe(
        historical_tickets,
        use_container_width=True
    )


# AUDIT LOG
elif page == "Audit Log":

    st.title("System Audit Log")

    if st.session_state.audit_log:

        audit_df = pd.DataFrame(
            st.session_state.audit_log
        )

        st.dataframe(
            audit_df,
            use_container_width=True
        )

        st.download_button(
            "Download Audit Log",
            audit_df.to_csv(index=False),
            file_name="audit_log.csv",
            mime="text/csv"
        )

    else:

        st.info("No audit events recorded yet.")


# ABOUT SYSTEM
elif page == "About System":

    st.title("About the System")

    st.write(
        "IT Support Ticket Classification and "
        "Resolution Automation"
    )

    st.subheader("Six Automation Layers")

    layers = {
        "Trigger": "Employee submits a ticket.",
        "Data": "Read and validate employee and ticket data.",
        "Decide": "Classify tickets and determine priority.",
        "Act": "Recommend actions and simulate ticket closure.",
        "Guard": "Enforce safety and approval requirements.",
        "Observe": "Record ticket history and audit events."
    }

    for layer, explanation in layers.items():

        st.markdown(
            f"**{layer}:** {explanation}"
        )

    st.subheader("Technologies")

    st.write(
        "Python, Pandas, Streamlit, TF-IDF, "
        "Logistic Regression and CSV."
    )

    st.subheader("System Limitations")

    st.write(
        "This prototype uses synthetic data. "
        "It does not connect to real company systems, "
        "verify actual employee identities, "
        "or perform real account changes."
    )

    st.write(
        "Ticket history and audit logs are stored "
        "in the current browser session and are "
        "not permanent company records."
    )
