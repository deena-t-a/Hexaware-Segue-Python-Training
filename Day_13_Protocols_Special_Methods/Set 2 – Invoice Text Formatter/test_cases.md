
# Test Cases – Invoice Text Formatter

## 1. Invoice Calculation Tests

| Test ID | Invoice Line | Quantity | Unit Price (₹) | Expected Amount (₹) |
|---|---|---:|---:|---:|
| TC01 | Laptop | 2 | 55,000.00 | 110,000.00 |
| TC02 | Wireless Mouse | 5 | 750.00 | 3,750.00 |
| TC03 | Keyboard | 3 | 1,200.00 | 3,600.00 |
| TC04 | Monitor | 2 | 12,500.00 | 25,000.00 |
| TC05 | USB Cable | 10 | 250.00 | 2,500.00 |

## 2. Invoice Total Tests

| Test ID | Input / Condition | Expected Result |
|---|---|---:|
| TC06 | Sum of all five line amounts | Subtotal = ₹144,850.00 |
| TC07 | Tax rate = 18% | Tax = ₹26,073.00 |
| TC08 | Subtotal + tax | Grand Total = ₹170,923.00 |
| TC09 | Invoice with no line items | Subtotal = ₹0.00, Tax = ₹0.00, Total = ₹0.00 |

## 3. String Building Tests

| Test ID | Method | Input | Expected Result |
|---|---|---|---|
| TC10 | `+=` | 1,000 line-item strings | Combined string containing all 1,000 items |
| TC11 | `join()` | 1,000 line-item strings | Same combined string as `+=` |
| TC12 | `StringIO` | 1,000 line-item strings | Same combined string as `+=` |
| TC13 | Output comparison | Results from all three methods | All outputs must be identical |
| TC14 | Timing measurement | 1,000 line-item strings | Execution time recorded for all three methods |

## 4. Special Method Tests

| Test ID | Object | Method | Expected Result |
|---|---|---|---|
| TC15 | Invoice | `str()` | Readable formatted invoice |
| TC16 | Invoice | `repr()` | Developer-oriented invoice representation |
| TC17 | InvoiceLine | `str()` | Readable description, quantity, price and amount |
| TC18 | InvoiceLine | `repr()` | Object representation with field values |

## 5. Final Constant Tests

| Test ID | Input / Condition | Expected Result |
|---|---|---|
| TC19 | Declare `TAX_RATE: Final[float] = 0.18` | Accepted by type checker |
| TC20 | Reassign `TAX_RATE = 0.20` in the demonstration file | mypy reports an error |
| TC21 | Run the main program without reassignment | Program executes successfully |

## 6. Printable Protocol Tests

| Test ID | Class | Required Method | Expected Result |
|---|---|---|---|
| TC22 | Invoice | `print_content()` | Returns formatted invoice |
| TC23 | PaymentReceipt | `print_content()` | Returns payment receipt |
| TC24 | DeliveryLabel | `print_content()` | Returns delivery label |
| TC25 | `display_printable(invoice)` | Printable object | Invoice content is displayed |
| TC26 | `display_printable(receipt)` | Printable object | Receipt content is displayed |
| TC27 | `display_printable(label)` | Printable object | Delivery label is displayed |

## 7. Overall Validation

| Test ID | Validation | Expected Result |
|---|---|---|
| TC28 | Run `invoice_formatter.py` | Program executes without errors |
| TC29 | Check invoice column alignment | Columns are aligned |
| TC30 | Check currency formatting | ₹ symbol and thousands separators are displayed |
| TC31 | Check `timing_results.txt` | File is created with measured timings |
| TC32 | Check Protocol implementation | All three unrelated classes are accepted |
