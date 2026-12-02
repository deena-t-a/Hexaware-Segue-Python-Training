
# Invoice Text Formatter

## Project Information

- **Project Name:** Invoice Text Formatter
- **Day:** 13
- **Set:** 2
- **Python Version:** Python 3.13
- **Domain:** Finance and Invoice Processing

## Business Scenario

A finance team needs to generate plain-text invoices for thousands of orders. The program formats invoice details, calculates tax, compares string-building techniques, and supports different printable documents.

## Tasks Implemented

### 1. String Building Performance

The program creates text for 1,000 line items using three approaches:

- `+=` – adds each string to the existing string.
- `''.join()` – combines a list of strings into one string.
- `io.StringIO` – writes strings to an in-memory text buffer.

The `perf_counter()` function measures the execution time of each method.

All three methods are checked to ensure that they produce identical output.

**Performance note:** `join()` is generally a good choice when combining a collection of strings. `StringIO` is useful when text is built incrementally. Repeated `+=` can be inefficient for large strings, although actual timings depend on the Python implementation and environment.

### 2. Invoice Formatting

The invoice uses:

- F-strings for dynamic values.
- Left and right alignment for columns.
- Thousands separators using `:,`.
- Two decimal places using `:.2f`.
- The Indian Rupee symbol (₹).
- A triple-quoted string template.

The invoice calculates:

- Subtotal
- Tax amount
- Grand total

### 3. Special Methods: `__str__()` and `__repr__()`

Both `Invoice` and `InvoiceLine` implement these methods.

| Method | Purpose | Typical use |
|---|---|---|
| `__str__()` | Produces a readable representation | `print(object)` and `str(object)` |
| `__repr__()` | Produces a developer-oriented representation | `repr(object)` and interactive debugging |

For this project:

- `str(invoice)` displays the formatted invoice.
- `repr(invoice)` displays the invoice number, customer, line count and total.
- `str(invoice_line)` displays a readable line item.
- `repr(invoice_line)` displays the object's field values.

### 4. `typing.Final`

The tax rate is declared as:

```python
TAX_RATE: Final[float] = 0.18
```

`Final` communicates that the variable should not be reassigned.

Python does not enforce this at runtime. A static type checker such as mypy can detect reassignment.

Run the demonstration:

```bash
mypy final_reassignment_demo.py
```

Expected diagnostic:

```text
Cannot assign to final name "TAX_RATE"
```

The reassignment in `final_reassignment_demo.py` is intentional and exists only to demonstrate the type-checking error.

### 5. Printable Protocol

A Protocol describes the methods an object must provide.

```python
class Printable(Protocol):
    def print_content(self) -> str:
        ...
```

Three unrelated classes satisfy this Protocol:

1. `Invoice`
2. `PaymentReceipt`
3. `DeliveryLabel`

They do not inherit from `Printable`. They satisfy it by implementing the required `print_content()` method.

This is called structural typing or duck typing.

## Project Structure

```text
Invoice_Text_Formatter/
├── venv/
├── invoice_formatter.py
├── final_reassignment_demo.py
├── sample_output.txt
├── timing_results.txt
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

### 4. Run the main program

```bash
python invoice_formatter.py
```

### 5. Check the Final reassignment example

```bash
mypy final_reassignment_demo.py
```

The main program generates `timing_results.txt` automatically.

## Expected Result

The program:

- Formats an invoice with aligned columns.
- Calculates subtotal, tax and grand total.
- Demonstrates three string-building techniques.
- Measures and records their execution times.
- Demonstrates `__str__()` and `__repr__()`.
- Demonstrates `Final` using a static type checker.
- Uses a Protocol with unrelated printable classes.
