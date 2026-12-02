from dataclasses import dataclass
from typing import Final, Protocol
from io import StringIO
from time import perf_counter


# ---------------------------------------------------------
# TASK 4: CONSTANT USING typing.Final
# ---------------------------------------------------------

TAX_RATE: Final[float] = 0.18
CURRENCY_SYMBOL: Final[str] = "₹"


# ---------------------------------------------------------
# TASK 5: PRINTABLE PROTOCOL
# ---------------------------------------------------------

class Printable(Protocol):
    """Any class implementing this method satisfies Printable."""

    def print_content(self) -> str:
        ...


# ---------------------------------------------------------
# INVOICE LINE CLASS
# ---------------------------------------------------------

@dataclass
class InvoiceLine:
    description: str
    quantity: int
    unit_price: float

    @property
    def amount(self) -> float:
        return self.quantity * self.unit_price

    def __str__(self) -> str:
        return (
            f"{self.description} | "
            f"Qty: {self.quantity} | "
            f"Unit Price: {CURRENCY_SYMBOL}{self.unit_price:,.2f} | "
            f"Amount: {CURRENCY_SYMBOL}{self.amount:,.2f}"
        )

    def __repr__(self) -> str:
        return (
            f"InvoiceLine(description={self.description!r}, "
            f"quantity={self.quantity!r}, "
            f"unit_price={self.unit_price!r})"
        )


# ---------------------------------------------------------
# INVOICE CLASS
# ---------------------------------------------------------

class Invoice:
    def __init__(
        self,
        invoice_number: str,
        customer_name: str,
        lines: list[InvoiceLine]
    ) -> None:
        self.invoice_number = invoice_number
        self.customer_name = customer_name
        self.lines = lines

    @property
    def subtotal(self) -> float:
        return sum(line.amount for line in self.lines)

    @property
    def tax_amount(self) -> float:
        return self.subtotal * TAX_RATE

    @property
    def total(self) -> float:
        return self.subtotal + self.tax_amount

    def format_invoice(self) -> str:
        """Create a neatly aligned plain-text invoice."""

        item_rows = []

        for index, line in enumerate(self.lines, start=1):
            item_rows.append(
                f"{index:<5}"
                f"{line.description:<30}"
                f"{line.quantity:>8}"
                f"{line.unit_price:>16,.2f}"
                f"{line.amount:>16,.2f}"
            )

        items_text = "\n".join(item_rows)

        # Triple-quoted invoice template
        template = f"""
===============================================================
                         TAX INVOICE
===============================================================

Invoice Number : {self.invoice_number}
Customer Name  : {self.customer_name}

---------------------------------------------------------------
{"No.":<5}{"Description":<30}{"Qty":>8}{"Unit Price":>16}{"Amount":>16}
---------------------------------------------------------------
{items_text}
---------------------------------------------------------------

Subtotal       : {CURRENCY_SYMBOL}{self.subtotal:,.2f}
Tax ({TAX_RATE:.0%})        : {CURRENCY_SYMBOL}{self.tax_amount:,.2f}
---------------------------------------------------------------
GRAND TOTAL    : {CURRENCY_SYMBOL}{self.total:,.2f}
===============================================================
                 Thank you for your business!
===============================================================
"""
        return template.strip()

    def print_content(self) -> str:
        """Printable protocol implementation."""
        return self.format_invoice()

    def __str__(self) -> str:
        return self.format_invoice()

    def __repr__(self) -> str:
        return (
            f"Invoice(invoice_number={self.invoice_number!r}, "
            f"customer_name={self.customer_name!r}, "
            f"line_count={len(self.lines)!r}, "
            f"total={self.total!r})"
        )


# ---------------------------------------------------------
# TASK 1: STRING BUILDING PERFORMANCE COMPARISON
# ---------------------------------------------------------

def build_using_plus(items: list[str]) -> str:
    result = ""

    for item in items:
        result += item

    return result


def build_using_join(items: list[str]) -> str:
    return "".join(items)


def build_using_stringio(items: list[str]) -> str:
    buffer = StringIO()

    for item in items:
        buffer.write(item)

    return buffer.getvalue()


def measure_performance(items: list[str]) -> dict[str, float]:
    methods = {
        "Using +=": build_using_plus,
        "Using join()": build_using_join,
        "Using StringIO": build_using_stringio,
    }

    results: dict[str, float] = {}

    print("\nSTRING BUILDING PERFORMANCE")
    print("-" * 55)

    expected = build_using_join(items)

    for method_name, function in methods.items():
        start = perf_counter()
        output = function(items)
        end = perf_counter()

        elapsed = end - start

        assert output == expected, f"{method_name} produced different output"

        results[method_name] = elapsed

        print(f"{method_name:<20}: {elapsed:.6f} seconds")

    return results


# ---------------------------------------------------------
# TASK 5: TWO UNRELATED PRINTABLE CLASSES
# ---------------------------------------------------------

class PaymentReceipt:
    def __init__(self, transaction_id: str, amount: float) -> None:
        self.transaction_id = transaction_id
        self.amount = amount

    def print_content(self) -> str:
        return (
            f"PAYMENT RECEIPT\n"
            f"Transaction ID: {self.transaction_id}\n"
            f"Amount Paid: {CURRENCY_SYMBOL}{self.amount:,.2f}"
        )


class DeliveryLabel:
    def __init__(self, recipient: str, address: str) -> None:
        self.recipient = recipient
        self.address = address

    def print_content(self) -> str:
        return (
            f"DELIVERY LABEL\n"
            f"Recipient: {self.recipient}\n"
            f"Address: {self.address}"
        )


def display_printable(document: Printable) -> None:
    """Accepts any object satisfying the Printable protocol."""
    print(document.print_content())


# ---------------------------------------------------------
# MAIN PROGRAM
# ---------------------------------------------------------

def main() -> None:

    # Create invoice line items
    invoice_lines = [
        InvoiceLine("Laptop", 2, 55000.00),
        InvoiceLine("Wireless Mouse", 5, 750.00),
        InvoiceLine("Keyboard", 3, 1200.00),
        InvoiceLine("Monitor", 2, 12500.00),
        InvoiceLine("USB Cable", 10, 250.00),
    ]

    invoice = Invoice(
        invoice_number="INV-2026-001",
        customer_name="ABC Technologies",
        lines=invoice_lines
    )

    # Display formatted invoice
    print(invoice)

    # Demonstrate __str__ and __repr__
    print("\nOBJECT REPRESENTATIONS")
    print("-" * 55)

    print("Invoice using str():")
    print(str(invoice))

    print("\nInvoice using repr():")
    print(repr(invoice))

    print("\nInvoiceLine using str():")
    print(str(invoice_lines[0]))

    print("\nInvoiceLine using repr():")
    print(repr(invoice_lines[0]))

    # Build 1,000 line items for performance testing
    performance_items = [
        f"Item {number:04d} | Quantity: 1 | Price: 100.00\n"
        for number in range(1, 1001)
    ]

    timing_results = measure_performance(performance_items)

    # Save timing results in a separate text file
    with open("timing_results.txt", "w", encoding="utf-8") as file:
        file.write("STRING BUILDING PERFORMANCE RESULTS\n")
        file.write("=" * 55 + "\n")

        for method, seconds in timing_results.items():
            file.write(f"{method:<20}: {seconds:.6f} seconds\n")

        file.write("\nAll three methods produced identical output.\n")

    print("\nTiming results saved to timing_results.txt")

    # Demonstrate Printable Protocol with unrelated classes
    print("\nPRINTABLE PROTOCOL DEMONSTRATION")
    print("-" * 55)

    receipt = PaymentReceipt("TXN1001", 10000.00)

    label = DeliveryLabel(
        "ABC Technologies",
        "Chennai, Tamil Nadu, India"
    )

    display_printable(invoice)
    print()
    display_printable(receipt)
    print()
    display_printable(label)


if __name__ == "__main__":
    main()
