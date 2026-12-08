
# IT Support Ticket Automation System

## Project Information

- Student: Anil Subedi
- Course: BUAN 6385 - Robotic Process Automation
- University: The University of Texas at Dallas
- Project: Final Individual Assignment

## 1. Project Overview

This project automates the initial processing of IT support
tickets related to Microsoft Outlook and Microsoft Teams.

The system uses machine learning and Python-based automation
rules to classify tickets, validate employee information,
identify duplicate requests, assign priorities, and recommend
appropriate actions.

The system also includes safety guards and human approval
to prevent unauthorized account changes.

## 2. Business Problem

IT support technicians receive many repetitive tickets
related to password resets, account lockouts, login issues,
and authentication problems.

Manually reviewing every ticket takes time and increases
the possibility of human error.

This project helps reduce repetitive work by automating
ticket classification, validation, and recommendations
while keeping important decisions under human control.

## 3. Technologies Used

- Python
- Pandas
- Scikit-learn
- TF-IDF
- Logistic Regression
- Streamlit
- Pytest
- CSV files
- Visual Studio Code

## 4. Dataset

The project uses fictional sample data:

- 15 employee records
- 15 historical IT support tickets
- 60 labeled machine learning records
- 6 ticket categories

Ticket categories:

1. Account Lockout
2. Password Reset
3. MFA Issue
4. Login Issue
5. Security Incident
6. Account Access

## 5. Automation Architecture

Trigger -> Data -> Decide -> Guard -> Act -> Observe

- Trigger: Employee submits an IT support ticket.
- Data: Validate employee information and ticket details.
- Decide: Classify the ticket and assign priority.
- Guard: Apply safety rules and confidence checks.
- Act: Recommend actions and request human approval.
- Observe: Record activities in the audit log.

## 6. Key Features

- Employee validation
- Duplicate ticket detection
- Machine learning classification
- Confidence score calculation
- Automatic priority assignment
- Recommended troubleshooting actions
- Security incident escalation
- Human-in-the-loop approval
- Emergency automation shutdown
- Ticket history
- Audit logging
- Interactive dashboard

## 7. Safety and Human Approval

The system requires human review when the model confidence
is below 60%.

Security incidents require additional security clearance.

The system does not automatically unlock accounts, reset
passwords, or modify employee access permissions.

Ticket closure requires the necessary human approvals
and confirmation of issue resolution.

An emergency switch allows users to disable automation.

## 8. Testing Results

### Automated Testing

- Total tests: 18
- Passed: 18
- Failed: 0
- Test pass rate: 100%
- Execution time: 3.59 seconds

### Baseline Machine Learning Evaluation

- Total records: 60
- Training records: 42
- Testing records: 18
- Correct predictions: 13
- Incorrect predictions: 5
- Accuracy: 72.22%
- Average precision: 71%
- Average recall: 72%
- Average F1-score: 70%

The baseline evaluation uses a small fictional dataset.
Further validation is required before real-world use.

## 9. Project Files

- app.py: Streamlit user interface
- automation.py: Automation and business rules
- classifier.py: Machine learning classification
- guards.py: Safety and approval rules
- test_automation.py: Automated test cases
- evaluate_model.py: Model evaluation
- requirements.txt: Required Python libraries
- data/: Sample datasets and evaluation results
- model_evaluation_report.txt: Evaluation report

## 10. How to Run the Application

Install the required Python libraries:

    python -m pip install -r requirements.txt

Start the Streamlit application:

    python -m streamlit run app.py

Open the application in a browser:

    http://localhost:8501

## 11. How to Run Automated Tests

    python -m pytest test_automation.py -v

## 12. How to Evaluate the Model

    python evaluate_model.py

## 13. Limitations and Future Improvements

- The system uses fictional employee and ticket data.
- The machine learning dataset is small.
- Human approvals are simulated.
- No real employee accounts are modified.
- Future improvements could include a larger dataset,
  database integration, email notifications, and integration
  with enterprise ticketing systems.

## 14. Conclusion

This project demonstrates how robotic process automation,
machine learning, and human decision-making can work
together to improve IT support operations.

The system reduces repetitive manual work while maintaining
safety, accountability, and human control.

## Disclaimer

This application is an educational prototype developed
for an academic assignment. It does not connect to or
modify real employee accounts.
