
# HOSPITAL BILLING MODEL

## 1. Project Overview

The Hospital Billing Model is a Python application designed to calculate bills for outpatient, inpatient and emergency hospital visits.

Each visit type follows a different billing rule while sharing a common invoice structure. The application maintains patient and doctor information, calculates individual bills, generates a bill summary and displays department-wise monthly collections.

## 2. Objectives

- Create a VisitType enumeration.
- Implement an abstract Visit base class.
- Develop OutPatientVisit, InPatientVisit and EmergencyVisit subclasses.
- Use a read-only property for the patient identifier.
- Demonstrate composition using Patient and Doctor objects.
- Store visits in a list.
- Generate a bill summary using a single polymorphic loop.
- Use a nested list for department-wise monthly totals.
- Explain the difference between inheritance and composition.

## 3. Technologies Used

- Programming Language: Python 3.13
- Concepts: Enum, Abstract Classes, Inheritance, Encapsulation, Composition, Polymorphism, Lists and Nested Lists.
- Modules: abc and enum

## 4. Project Files

| File Name | Description |
|---|---|
| hospital_billing.py | Main Python source code |
| sample_output.txt | Sample console output |
| README.md | Project documentation |
| requirements.txt | External dependencies |
| class_diagram.md | UML class diagram |
| test_cases.md | Test cases and expected results |

## 5. Billing Rules

The application uses the following illustrative billing rules:

### Outpatient Visit

Bill = Consultation Fee + Laboratory Charges

Example:
- Consultation Fee = Rs. 800
- Laboratory Charges = Rs. 1,200
- Total = Rs. 2,000

### Inpatient Visit

Bill = (Number of Days × Daily Charge) + Treatment Charges

Example:
- Number of Days = 3
- Daily Charge = Rs. 5,000
- Treatment Charges = Rs. 4,500
- Total = Rs. 19,500

### Emergency Visit

Bill = Base Charge + Emergency Surcharge

Emergency Surcharge = Base Charge × 20%

Example:
- Base Charge = Rs. 3,000
- Surcharge = Rs. 600
- Total = Rs. 3,600

## 6. Object-Oriented Programming Concepts

### Abstraction
Visit is an abstract base class containing the abstract calculate_bill() method.

### Inheritance
OutPatientVisit, InPatientVisit and EmergencyVisit inherit from Visit and implement their own billing rules.

### Encapsulation
The patient identifier is exposed through a read-only property named patient_identifier.

### Polymorphism
The bill summary uses one loop to call calculate_bill() for different visit types. The appropriate subclass implementation is executed at runtime.

### Composition
A Visit contains references to a Patient and a Doctor object. This demonstrates a HAS-A relationship.

### Nested Lists
A two-dimensional list stores monthly collections for different hospital departments. Row totals, column totals and the grand total are calculated.

## 7. How to Run the Project

### Step 1: Create a virtual environment

```bash
python -m venv venv
```

### Step 2: Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Execute the program

```bash
python hospital_billing.py
```

## 8. Expected Output

The application displays:

- Individual hospital invoices.
- Patient and doctor details.
- Outpatient, inpatient and emergency bills.
- Total number of visits.
- Total hospital billing revenue.
- Department-wise monthly collections.
- Row totals, column totals and grand total.

Refer to sample_output.txt for the sample console output.

## 9. Conclusion

The Hospital Billing Model demonstrates how object-oriented programming can be used to develop a structured billing application. It applies abstraction, inheritance, encapsulation, composition and polymorphism while using lists and nested lists to manage hospital billing information.
