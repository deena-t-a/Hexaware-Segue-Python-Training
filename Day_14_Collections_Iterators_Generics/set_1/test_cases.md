
# Test Cases – Support Ticket Queue

## 1. Test Data Validation

The project uses 30 input records stored in `test_data.txt`.

| Test ID | Input Condition | Expected Result |
|---|---|---|
| TC01 | Load all 30 ticket records | 30 tickets loaded |
| TC02 | Ticket with priority 5 | Accepted as highest priority |
| TC03 | Ticket with priority 1 | Accepted as lowest priority |
| TC04 | Ticket with resolved status Y | Marked resolved |
| TC05 | Ticket with resolved status N | Marked unresolved |

## 2. Duplicate Removal Tests

| Test ID | Original Ticket | Duplicate Ticket | Expected Result |
|---|---|---|---|
| TC06 | T001 | T026 | Keep T001 |
| TC07 | T002 | T027 | Keep T002 |
| TC08 | T003 | T028 | Keep T003 |
| TC09 | T004 | T029 | Keep T004 |
| TC10 | T005 | T030 | Keep T005 |
| TC11 | All 30 records | Duplicate removal | 25 unique tickets |
| TC12 | Same user, different summary | Different ticket identity | Keep both tickets |
| TC13 | Different user, same summary | Different ticket identity | Keep both tickets |

## 3. Sorting Tests

| Test ID | Condition | Expected Result |
|---|---|---|
| TC14 | Different priorities | Higher priority first |
| TC15 | Same priority, different creation times | Earlier ticket first |
| TC16 | Same priority and creation time | Lower ticket number first |
| TC17 | Chronological sorting using attrgetter | Earlier creation time first |
| TC18 | All 25 unique tickets sorted | 25 tickets displayed |

## 4. Priority Queue Tests

| Test ID | Condition | Expected Result |
|---|---|---|
| TC19 | Priority 5 versus priority 2 | Priority 5 served first |
| TC20 | Two tickets with priority 4 | Earlier ticket served first |
| TC21 | Same priority and creation time | Lower ticket number served first |
| TC22 | Process complete heap | All 25 tickets served |
| TC23 | Empty heap | No ticket returned |

## 5. Counter and defaultdict Tests

| Test ID | Input | Expected Result |
|---|---|---|
| TC24 | Count Access tickets | 7 |
| TC25 | Count Billing tickets | 7 |
| TC26 | Count Technical tickets | 7 |
| TC27 | Count Account tickets | 4 |
| TC28 | Count Asha tickets | 5 |
| TC29 | Count Ravi tickets | 5 |
| TC30 | Count Kiran tickets | 3 |

## 6. Custom Iterator Tests

| Test ID | Input Condition | Expected Result |
|---|---|---|
| TC31 | Iterator receives unique tickets | Iterator created |
| TC32 | Resolved ticket encountered | Ticket skipped |
| TC33 | Unresolved ticket encountered | Ticket yielded |
| TC34 | All tickets processed | StopIteration raised |
| TC35 | Complete unique ticket list | 17 unresolved tickets yielded |
| TC36 | All unresolved tickets counted | 8 resolved tickets remain |

## 7. Overall Validation

| Test ID | Validation | Expected Result |
|---|---|---|
| TC37 | Run support_ticket_queue.py | Program executes successfully |
| TC38 | Check duplicate removal | 30 becomes 25 |
| TC39 | Compare sorting and heap order | Same service order |
| TC40 | Check category totals | Total equals 25 |
| TC41 | Check user totals | Total equals 25 |
| TC42 | Check unresolved and resolved totals | 17 + 8 = 25 |
