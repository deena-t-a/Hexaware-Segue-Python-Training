
# CUSTOMER MASTER DE-DUPLICATION

## 1. Project Overview

The Customer Master De-duplication application is developed for a CRM team that receives customer records from multiple channels.

The application identifies duplicate customer records using normalized email addresses. It also demonstrates Python special methods, frozen dataclasses, NamedTuple, string operations, protocols, class methods and static methods.

## 2. Objectives

- Implement __eq__, __hash__, __repr__ and __str__.
- Normalize email addresses before comparing customers.
- Remove duplicate customer records using a set.
- Create a frozen dataclass and a NamedTuple value object.
- Compare mutability, memory usage and default behavior.
- Demonstrate string cleaning and phone masking.
- Explain string immutability and interning using id().
- Create a Notifier protocol.
- Implement EmailNotifier and SmsNotifier without inheritance.
- Demonstrate @classmethod and @staticmethod.
- Use typing.Final for constants.

## 3. Technologies Used

- Programming Language: Python 3.13
- Concepts: Protocols, Class Methods, Static Methods, typing.Final, String API, Dunder Methods, Dataclasses, NamedTuple and Sets.
- Modules: typing, dataclasses and sys.

## 4. Project Files

| File Name | Description |
|---|---|
| customer_master.py | Main Python source code |
| sample_output.txt | Sample console output |
| README.md | Project documentation |
| requirements.txt | Dependencies |
| test_cases.md | Test scenarios and expected results |

## 5. Main Features

### Customer De-duplication

Customer objects are compared using normalized email addresses.

Email normalization:
- Removes leading and trailing spaces.
- Converts uppercase characters to lowercase using casefold().

A set uses __hash__() and __eq__() to remove duplicate records.

### Frozen Dataclass

CustomerData is implemented using @dataclass(frozen=True).

It provides:
- Automatically generated initializer.
- Automatically generated representation.
- Value-based equality.
- Hashability when frozen and equality is enabled.
- Protection against attribute modification.

### NamedTuple

CustomerTuple is implemented using typing.NamedTuple.

It provides:
- Immutable tuple-based records.
- Named attribute access.
- Index-based access.
- Unpacking support.
- Value-based equality and hashing.

### String Handling

The StringCleaner class provides:
- strip() for removing surrounding whitespace.
- casefold() for case normalization.
- split() for separating first and last names.
- Phone masking to hide all but the last four digits.

### Protocol

Notifier defines a send() method.

EmailNotifier and SmsNotifier implement this method independently without inheriting from Notifier.

This demonstrates structural typing.

### Class and Static Methods

- from_csv_line() is a class method that creates a Customer object from a CSV record.
- is_valid_email() is a static method that validates an email address.

## 6. Special Methods

| Method | Purpose |
|---|---|
| __eq__() | Compares customers using normalized email |
| __hash__() | Generates a hash using normalized email |
| __repr__() | Provides a developer-friendly representation |
| __str__() | Provides a readable customer representation |

## 7. How to Run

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

### Step 4: Run the program

```bash
python customer_master.py
```

## 8. Expected Result

The application displays:
- Original customer records.
- Unique customer records after de-duplication.
- Duplicate count.
- Customer created from CSV.
- Email and SMS notification demonstrations.
- Frozen dataclass and NamedTuple comparisons.
- String cleaning and phone masking.
- String object identity before and after interning.

## 9. Conclusion

The Customer Master De-duplication application demonstrates how Python features can be used to create reliable customer records. Special methods and sets help remove duplicates, while dataclasses and NamedTuple provide alternative value-object implementations. Protocols enable flexible notification services without inheritance.

Important Theory Note: __eq__() and __hash__() Consistency


# __EQ__ AND __HASH__ CONSISTENCY

## 1. __eq__()

The __eq__() method compares two Customer objects using their normalized email addresses.

For example:

Customer("Arun", "ARUN@example.com", "9876543210")

Customer("Arun K", " arun@EXAMPLE.com ", "9876543210")

Both objects have the normalized email:

arun@example.com

Therefore, both objects are considered equal.

## 2. __hash__()

The __hash__() method generates a hash value using the normalized email address.

Example:

def __hash__(self):
    return hash(self.email)

## 3. Consistency Rule

If two objects are equal, they must have the same hash value.

If:

customer1 == customer2

Then:

hash(customer1) == hash(customer2)

However, two objects with the same hash are not necessarily equal.

## 4. Importance in Sets

Python sets use hashing to locate objects and equality to identify duplicates.

When two Customer objects have the same normalized email:
- Their hash values are equal.
- Their equality comparison returns True.
- The set retains only one of them.

The email property is read-only so that the hash-related identity cannot accidentally change after the object is created.

## 5. Conclusion

Both __eq__() and __hash__() must use the same normalized email field. This ensures reliable duplicate removal when Customer objects are stored in sets or used as dictionary keys.
