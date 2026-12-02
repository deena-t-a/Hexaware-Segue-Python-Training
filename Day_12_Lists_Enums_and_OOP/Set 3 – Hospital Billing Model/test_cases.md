
# TEST CASES – HOSPITAL BILLING MODEL

## 1. Objective

The objective of testing is to verify patient and doctor creation, visit creation, billing calculations, read-only patient identifier access, polymorphic bill summaries and department-wise monthly totals.

## 2. Outpatient Billing Tests

| Test ID | Consultation Fee | Lab Charges | Expected Bill |
|---|---:|---:|---:|
| TC01 | Rs. 800 | Rs. 1,200 | Rs. 2,000 |
| TC02 | Rs. 500 | Rs. 500 | Rs. 1,000 |
| TC03 | Rs. 1,000 | Rs. 0 | Rs. 1,000 |
| TC04 | Rs. 0 | Rs. 1,500 | Rs. 1,500 |

## 3. Inpatient Billing Tests

| Test ID | Days | Daily Charge | Treatment Charges | Expected Bill |
|---|---:|---:|---:|---:|
| TC05 | 3 | Rs. 5,000 | Rs. 4,500 | Rs. 19,500 |
| TC06 | 1 | Rs. 3,000 | Rs. 2,000 | Rs. 5,000 |
| TC07 | 5 | Rs. 2,000 | Rs. 1,000 | Rs. 11,000 |
| TC08 | 0 | Rs. 5,000 | Rs. 1,000 | ValueError |

## 4. Emergency Billing Tests

| Test ID | Base Charge | Surcharge Rate | Expected Bill |
|---|---:|---:|---:|
| TC09 | Rs. 3,000 | 20% | Rs. 3,600 |
| TC10 | Rs. 5,000 | 20% | Rs. 6,000 |
| TC11 | Rs. 2,000 | 10% | Rs. 2,200 |
| TC12 | Rs. 3,000 | 0% | Rs. 3,000 |
| TC13 | Rs. 3,000 | 120% | ValueError |

## 5. Patient and Doctor Validation Tests

| Test ID | Input | Expected Result |
|---|---|---|
| TC14 | Patient ID = P101 | Accepted |
| TC15 | Empty patient ID | ValueError |
| TC16 | Patient age = 35 | Accepted |
| TC17 | Patient age = 0 | ValueError |
| TC18 | Doctor ID = D101 | Accepted |
| TC19 | Empty doctor name | ValueError |
| TC20 | Empty department | ValueError |

## 6. Patient Identifier Property Tests

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| TC21 | Read patient_identifier | Patient ID returned |
| TC22 | Attempt to assign a new patient_identifier | AttributeError |
| TC23 | Read patient ID through the invoice | Correct patient ID displayed |

## 7. Polymorphism and Summary Tests

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| TC24 | Create an outpatient visit | Outpatient bill calculated |
| TC25 | Create an inpatient visit | Inpatient bill calculated |
| TC26 | Create an emergency visit | Emergency bill calculated |
| TC27 | Store all three visits in a list | All visits stored successfully |
| TC28 | Generate bill summary | All three visit types processed using one loop |
| TC29 | Calculate total revenue | Rs. 25,100 |

## 8. Department Collection Tests

| Test ID | Test Scenario | Expected Result |
|---|---|---:|
| TC30 | Cardiology row total | Rs. 41,000 |
| TC31 | Orthopedics row total | Rs. 34,000 |
| TC32 | Emergency row total | Rs. 54,000 |
| TC33 | January column total | Rs. 40,000 |
| TC34 | February column total | Rs. 42,000 |
| TC35 | March column total | Rs. 47,000 |
| TC36 | Grand total | Rs. 129,000 |

## 9. Conclusion

The test cases cover all three visit types, billing formulas, input validation, read-only patient identification, polymorphism and department-wise monthly calculations.

The expected values are based on the illustrative billing rates defined in hospital_billing.py.
