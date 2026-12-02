
# TEST CASES – INSURANCE POLICY HIERARCHY

## 1. Objective

The purpose of testing is to verify that the insurance policy application correctly creates policy objects, validates policy numbers, calculates premiums, manages policy collections and generates regional collection totals.

## 2. Policy Premium Test Cases

| Test ID | Policy Type | Test Input | Expected Result |
|---|---|---|---|
| TC01 | Motor | MTR1001, Sum Insured = 800000, Vehicle Age = 2, Type = Sedan | Premium = ₹22,400.00 |
| TC02 | Motor | MTR1002, Sum Insured = 1200000, Vehicle Age = 4, Type = SUV | Premium = ₹38,160.00 |
| TC03 | Health | HLT2001, Sum Insured = 500000, Age = 30, Dependants = 2 | Premium = ₹10,500.00 |
| TC04 | Health | HLT2002, Sum Insured = 1000000, Age = 45, Dependants = 3 | Premium calculated using the health formula |
| TC05 | Travel | TRV3001, Sum Insured = 200000, Trip Days = 10, High Risk = False | Premium calculated using the travel formula |
| TC06 | Travel | TRV3002, Sum Insured = 500000, Trip Days = 20, High Risk = True | Premium calculated using the high-risk factor |
| TC07 | Home | HOM4001, Sum Insured = 7500000, Property Age = 5 | Premium = ₹12,375.00 |
| TC08 | Home | HOM4002, Sum Insured = 6000000, Property Age = 5 | Premium = ₹11,250.00 |

Note: The premium formulas and rates are illustrative assumptions used in this assignment.

## 3. Policy Number Validation Tests

| Test ID | Input | Expected Result |
|---|---|---|
| TC09 | MTR1001 | Accepted |
| TC10 | hlt2001 | Accepted and converted to uppercase |
| TC11 | Empty string | ValueError |
| TC12 | ABC-123 | ValueError if special characters are disallowed |

## 4. Policy Status Tests

| Test ID | Status | Expected Result |
|---|---|---|
| TC13 | DRAFT | Valid enum value |
| TC14 | ACTIVE | Valid enum value |
| TC15 | LAPSED | Valid enum value |
| TC16 | CANCELLED | Valid enum value |

## 5. Portfolio Tests

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| TC17 | Add a MotorPolicy object | Policy added successfully |
| TC18 | Add a HealthPolicy object | Policy added successfully |
| TC19 | Add a TravelPolicy object | Policy added successfully |
| TC20 | Add a HomePolicy object | Policy added successfully |
| TC21 | Generate a report for 8 policies | All 8 policy premiums displayed |

## 6. Regional Collection Tests

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| TC22 | Calculate North region total | ₹385,500 |
| TC23 | Calculate South region total | ₹448,500 |
| TC24 | Calculate East region total | ₹299,500 |
| TC25 | Calculate West region total | ₹337,500 |
| TC26 | Calculate January total | ₹481,000 |
| TC27 | Calculate February total | ₹500,500 |
| TC28 | Calculate March total | ₹489,500 |
| TC29 | Calculate grand total | ₹1,471,000 |

## 7. Conclusion

The test cases cover policy creation, premium calculations, policy number validation, enumeration values, portfolio management and regional collection calculations.

The application should produce the expected results when the test inputs and formulas match the implemented source code.
