
# TEST CASES – CUSTOMER MASTER DE-DUPLICATION

## 1. Objective

The objective is to test customer creation, email normalization, duplicate removal, special methods, value objects, string handling, notifications and alternative constructors.

## 2. Customer De-duplication Test Cases

| Test ID | Customer Name | Email Input | Phone | Expected Result |
|---|---|---|---|---|
| TC01 | Arun Kumar | ARUN@example.com | 9876543210 | Customer created |
| TC02 | Arun K | arun@EXAMPLE.com | 9876543210 | Duplicate of TC01 |
| TC03 | Priya Sharma | priya@example.com | 9123456780 | Customer created |
| TC04 | Rahul Das | rahul@example.com | 9988776655 | Customer created |
| TC05 | Priya S | PRIYA@EXAMPLE.COM | 9123456780 | Duplicate of TC03 |

Expected result:
- Original records: 5
- Unique records: 3
- Duplicates removed: 2

## 3. Dunder Method Test Cases

| Test ID | Method | Test Scenario | Expected Result |
|---|---|---|---|
| TC06 | __eq__ | Compare emails with different letter cases | Equal |
| TC07 | __eq__ | Compare different email addresses | Not equal |
| TC08 | __hash__ | Hash customers with identical normalized emails | Same hash value |
| TC09 | __repr__ | Display Customer object representation | Developer-friendly representation |
| TC10 | __str__ | Print Customer object | Readable customer details |
| TC11 | __hash__ | Add duplicate customers to a set | One record retained |
| TC12 | email property | Attempt to change customer email | AttributeError |

## 4. Frozen Dataclass and NamedTuple Tests

| Test ID | Object Type | Test Scenario | Expected Result |
|---|---|---|---|
| TC13 | CustomerData | Create object with uppercase email | Email normalized |
| TC14 | CustomerData | Attempt to modify name | FrozenInstanceError |
| TC15 | CustomerData | Compare two identical objects | Equal |
| TC16 | CustomerData | Generate hash | Hash generated |
| TC17 | CustomerTuple | Create NamedTuple object | Object created |
| TC18 | CustomerTuple | Attempt to modify name | AttributeError |
| TC19 | CustomerTuple | Access value using index | Correct value returned |
| TC20 | CustomerTuple | Unpack object | Values assigned successfully |

## 5. String Handling Test Cases

| Test ID | Operation | Input | Expected Result |
|---|---|---|---|
| TC21 | strip() | "  Arun Kumar  " | "Arun Kumar" |
| TC22 | casefold() | "ARUN@EXAMPLE.COM" | "arun@example.com" |
| TC23 | split() | "Arun Kumar" | First = Arun, Last = Kumar |
| TC24 | split() | "Arun" | First = Arun, Last = empty |
| TC25 | mask_phone() | "+91 9876543210" | "********3210" |
| TC26 | mask_phone() | "123" | "***" |
| TC27 | String immutability | "  Customer Master  " | Original string unchanged after strip() |
| TC28 | String interning | Two identical dynamically created strings | Same object after sys.intern() |

## 6. Protocol Test Cases

| Test ID | Notifier | Test Input | Expected Result |
|---|---|---|---|
| TC29 | EmailNotifier | arun@example.com and update message | Email notification displayed |
| TC30 | SmsNotifier | 9876543210 and update message | SMS notification displayed |
| TC31 | EmailNotifier | Call through notify_customer() | Successful method call |
| TC32 | SmsNotifier | Call through notify_customer() | Successful method call |

## 7. Class Method and Static Method Tests

| Test ID | Method | Input | Expected Result |
|---|---|---|---|
| TC33 | from_csv_line() | Meera Nair, MEERA@example.com, 9876501234 | Customer object created |
| TC34 | from_csv_line() | Only two CSV fields | ValueError |
| TC35 | is_valid_email() | meera@example.com | True |
| TC36 | is_valid_email() | invalid-email | False |
| TC37 | is_valid_email() | user@domain.com | True |
| TC38 | is_valid_email() | user@domain | False |

## 8. Conclusion

The test cases verify duplicate removal, equality and hashing consistency, immutable value objects, string processing, protocol-based notifications and customer construction using class and static methods.
