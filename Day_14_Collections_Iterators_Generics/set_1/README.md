
# Support Ticket Queue

## Project Information

- **Project Name:** Support Ticket Queue

## Business Scenario

A service desk receives support tickets from different users. Each ticket has a priority, creation time, category and resolution status.

The system removes duplicate tickets, sorts tickets, serves high-priority tickets first, generates reports and displays unresolved tickets.

## Tasks Implemented

### Task 1: Remove Duplicate Tickets Using a Set

The system identifies duplicate tickets using:

- User name
- Ticket summary

Both values are normalized using `strip()` and `casefold()`.

A set stores the identity of each ticket:

```python
seen: set[tuple[str, str]] = set()
```

Before removing duplicates, tickets are sorted by creation time and ticket number. Therefore, the earliest ticket is retained.

For this project:

- Original tickets: 30
- Duplicate tickets: 5
- Unique tickets: 25

### Task 2: Sort Tickets

The sorting order is:

1. Priority in descending order.
2. Creation time in ascending order.
3. Ticket number in ascending order.

A key function is used:

```python
key=lambda ticket: (
    -ticket.priority,
    *attrgetter("created_at", "ticket_no")(ticket)
)
```

A negative priority is used because Python sorts in ascending order by default.

The `operator.attrgetter()` function retrieves the creation time and ticket number for tie-breaking.

### Task 3: Priority Queue Using heapq

The `heapq` module implements a min-heap.

To serve the highest-priority ticket first, priority is stored as a negative value.

```python
heapq.heappush(
    heap,
    (
        -ticket.priority,
        ticket.created_at,
        ticket.ticket_no,
        ticket
    )
)
```

Tie-breaking rules:

- Higher priority is served first.
- If priorities are equal, the earlier ticket is served first.
- If creation times are also equal, the lower ticket number is served first.

### Task 4: Counter and defaultdict

#### Counter

`Counter` counts tickets in each category.

Example:

```python
Counter(ticket.category for ticket in unique_tickets)
```

Expected category totals:

| Category | Tickets |
|---|---:|
| Access | 7 |
| Account | 4 |
| Billing | 7 |
| Technical | 7 |

#### defaultdict

`defaultdict(int)` counts tickets for each user without manually checking whether a key already exists.

```python
counts: defaultdict[str, int] = defaultdict(int)

for ticket in unique_tickets:
    counts[ticket.user] += 1
```

Expected user totals:

| User | Tickets |
|---|---:|
| Arjun | 4 |
| Asha | 5 |
| Kiran | 3 |
| Meena | 4 |
| Priya | 4 |
| Ravi | 5 |

### Task 5: Custom Iterator

The `UnresolvedTicketIterator` class implements:

- `__iter__()` returns the iterator object.
- `__next__()` searches for the next unresolved ticket.
- `StopIteration` indicates that no more unresolved tickets exist.

The iterator skips resolved tickets and yields only unresolved tickets.

Expected result:

- Resolved tickets: 8
- Unresolved tickets: 17

## Collections and Generics Used

| Collection / Feature | Usage |
|---|---|
| List | Stores all ticket objects |
| Tuple | Stores the duplicate identity |
| Set | Tracks previously seen ticket identities |
| Dictionary | Demonstrates key-value storage using objects |
| `sorted()` | Sorts tickets |
| `attrgetter()` | Retrieves sorting attributes |
| `heapq` | Implements priority-based service |
| `Counter` | Counts tickets per category |
| `defaultdict` | Counts tickets per user |
| Custom iterator | Yields unresolved tickets |
| Generic type annotations | Uses `list[Ticket]`, `set[tuple[str, str]]`, `Counter[str]` and `defaultdict[str, int]` |

The type annotations specify the expected types of collection elements and dictionary keys and values.

## Project Structure

```text
Support_Ticket_Queue/
├── venv/
├── support_ticket_queue.py
├── test_data.txt
├── sample_output.txt
├── README.md
├── requirements.txt
└── test_cases.md
```

## How to Run

### 1. Create a virtual environment

```bash
python -m venv venv
```

### 2. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the program

```bash
python support_ticket_queue.py
```

Keep `test_data.txt` in the same directory as the Python source file.

## Expected Result

The program:

- Loads 30 support tickets.
- Removes 5 duplicate tickets.
- Retains 25 unique tickets.
- Sorts tickets by priority and tie-breaking rules.
- Serves tickets using a heap-based priority queue.
- Generates category and user reports.
- Displays 17 unresolved tickets using a custom iterator.
