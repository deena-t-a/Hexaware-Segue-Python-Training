
# TEST CASES – VEHICLE RENTAL SYSTEM

## 1. Objective

The objective of testing is to verify vehicle creation, property validation, rental calculations, late-fee calculations, billing, rental management and total revenue generation.

## 2. Vehicle Rate Test Cases

| Test ID | Vehicle Type | Daily Rate Input | Expected Daily Rate |
|---|---|---:|---:|
| TC01 | Car | Car | Rs. 2,500 |
| TC02 | Bike | Bike | Rs. 800 |
| TC03 | Van | Van | Rs. 4,000 |

## 3. Late Fee Test Cases

| Test ID | Vehicle Type | Late Days | Expected Late Fee |
|---|---|---:|---:|
| TC04 | Car | 1 | Rs. 500 |
| TC05 | Car | 3 | Rs. 1,500 |
| TC06 | Bike | 2 | Rs. 200 |
| TC07 | Bike | 4 | Rs. 400 |
| TC08 | Van | 1 | Rs. 800 |
| TC09 | Van | 3 | Rs. 2,400 |
| TC10 | Car | 0 | Rs. 0 |

## 4. Vehicle Property Validation Tests

| Test ID | Property | Input | Expected Result |
|---|---|---|---|
| TC11 | Registration Number | TN01AB1234 | Accepted |
| TC12 | Registration Number | tn01ab1234 | Accepted and converted to uppercase |
| TC13 | Registration Number | Empty string | ValueError |
| TC14 | Mileage | 15000 | Accepted |
| TC15 | Mileage | 0 | Accepted |
| TC16 | Mileage | -500 | ValueError |

## 5. Rental Calculation Test Cases

| Test ID | Vehicle | Rental Days | Late Days | Expected Rental Amount |
|---|---|---:|---:|---:|
| TC17 | Car | 3 | 1 | Rs. 8,000 |
| TC18 | Bike | 2 | 2 | Rs. 1,800 |
| TC19 | Van | 4 | 0 | Rs. 16,000 |
| TC20 | Car | 1 | 0 | Rs. 2,500 |
| TC21 | Bike | 5 | 3 | Rs. 4,300 |
| TC22 | Van | 2 | 1 | Rs. 8,800 |

## 6. Rental Input Validation Tests

| Test ID | Input | Expected Result |
|---|---|---|
| TC23 | Rental Days = 3 | Accepted |
| TC24 | Rental Days = 0 | ValueError |
| TC25 | Rental Days = -2 | ValueError |
| TC26 | Late Days = 0 | Accepted |
| TC27 | Late Days = -1 | ValueError |

## 7. Rental Manager and Revenue Tests

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| TC28 | Add one car rental | Rental added successfully |
| TC29 | Add one bike rental | Rental added successfully |
| TC30 | Add one van rental | Rental added successfully |
| TC31 | Calculate revenue for all three sample rentals | Rs. 25,800 |
| TC32 | Count sample rentals | 3 |

## 8. Billing and Reporting Tests

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| TC33 | Generate car rental bill | Customer, vehicle and charges displayed |
| TC34 | Generate bike rental bill | Customer, vehicle and charges displayed |
| TC35 | Generate van rental bill | Customer, vehicle and charges displayed |
| TC36 | Print rental report | All three rental records displayed |
| TC37 | Print revenue summary | Total revenue displayed as Rs. 25,800 |

## 9. Conclusion

The test cases verify the different vehicle rates, late fees, property validations, rental amount calculations, billing operations and revenue summary.

All expected values are based on the illustrative rates defined in vehicle_rental.py.
