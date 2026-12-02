
from typing import Protocol, NamedTuple, Final
from dataclasses import dataclass
import sys


# --------------------------------------------------
# CONSTANTS USING typing.Final
# --------------------------------------------------

COMPANY_NAME: Final[str] = "ABC Customer Solutions"
DEFAULT_COUNTRY_CODE: Final[str] = "+91"


# --------------------------------------------------
# 1. CUSTOMER CLASS WITH DUNDER METHODS
# --------------------------------------------------

class Customer:

    def __init__(
        self,
        name: str,
        email: str,
        phone: str
    ):
        self.name: str = name.strip()
        self.email: str = self.normalize_email(email)
        self.phone: str = phone.strip()

    @staticmethod
    def normalize_email(email: str) -> str:
        return email.strip().casefold()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Customer):
            return NotImplemented

        return self.email == other.email

    def __hash__(self) -> int:
        return hash(self.email)

    def __repr__(self) -> str:
        return (
            f"Customer(name={self.name!r}, "
            f"email={self.email!r}, "
            f"phone={self.phone!r})"
        )

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"


# --------------------------------------------------
# 2. FROZEN DATACLASS
# --------------------------------------------------

@dataclass(frozen=True)
class CustomerData:
    name: str
    email: str
    phone: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", self.name.strip())
        object.__setattr__(
            self,
            "email",
            self.email.strip().casefold()
        )
        object.__setattr__(self, "phone", self.phone.strip())


# --------------------------------------------------
# 3. NAMEDTUPLE VALUE OBJECT
# --------------------------------------------------

class CustomerTuple(NamedTuple):
    name: str
    email: str
    phone: str


# --------------------------------------------------
# 4. STRING HANDLING METHODS
# --------------------------------------------------

class StringCleaner:

    @staticmethod
    def clean_name(full_name: str) -> tuple[str, str]:
        cleaned_name: str = " ".join(full_name.strip().split())

        parts: list[str] = cleaned_name.split(maxsplit=1)

        first_name: str = parts[0] if parts else ""
        last_name: str = parts[1] if len(parts) > 1 else ""

        return first_name, last_name

    @staticmethod
    def normalize_text(text: str) -> str:
        return text.strip().casefold()

    @staticmethod
    def mask_phone(phone: str) -> str:
        digits: str = "".join(
            character for character in phone
            if character.isdigit()
        )

        if len(digits) < 4:
            return "*" * len(digits)

        return "*" * (len(digits) - 4) + digits[-4:]


# --------------------------------------------------
# 5. NOTIFIER PROTOCOL
# --------------------------------------------------

class Notifier(Protocol):

    def send(self, recipient: str, message: str) -> None:
        ...


# --------------------------------------------------
# 6. EMAIL NOTIFIER
# --------------------------------------------------

class EmailNotifier:

    def send(self, recipient: str, message: str) -> None:
        print(
            f"EMAIL sent to {recipient}: {message}"
        )


# --------------------------------------------------
# 7. SMS NOTIFIER
# --------------------------------------------------

class SmsNotifier:

    def send(self, recipient: str, message: str) -> None:
        print(
            f"SMS sent to {recipient}: {message}"
        )


# --------------------------------------------------
# 8. NOTIFICATION FUNCTION
# --------------------------------------------------

def notify_customer(
    notifier: Notifier,
    recipient: str,
    message: str
) -> None:
    notifier.send(recipient, message)


# --------------------------------------------------
# 9. CLASS METHOD AND STATIC METHOD
# --------------------------------------------------

class CustomerFactory:

    @classmethod
    def from_csv_line(cls, csv_line: str) -> Customer:
        fields: list[str] = [
            field.strip() for field in csv_line.split(",")
        ]

        if len(fields) != 3:
            raise ValueError(
                "CSV line must contain name, email and phone."
            )

        name, email, phone = fields

        if not cls.is_valid_email(email):
            raise ValueError("Invalid email address.")

        return Customer(name, email, phone)

    @staticmethod
    def is_valid_email(email: str) -> bool:
        cleaned_email: str = email.strip()

        if cleaned_email.count("@") != 1:
            return False

        local_part, domain = cleaned_email.split("@")

        return (
            bool(local_part)
            and "." in domain
            and not domain.startswith(".")
            and not domain.endswith(".")
            and " " not in cleaned_email
        )


# --------------------------------------------------
# 10. DATACLASS AND NAMEDTUPLE COMPARISON
# --------------------------------------------------


def compare_value_objects() -> None:

    data_customer = CustomerData(
        "Arun Kumar",
        " ARUN@EXAMPLE.COM ",
        "9876543210"
    )

    tuple_customer = CustomerTuple(
        "Arun Kumar",
        "arun@example.com",
        "9876543210"
    )

    print("\n========== VALUE OBJECT COMPARISON ==========")

    print("Frozen Dataclass:", data_customer)
    print("NamedTuple      :", tuple_customer)

    print("\n--- Mutability Test ---")

    # Normal Customer objects are mutable.
    normal_customer = Customer(
        "Arun Kumar",
        "arun@example.com",
        "9876543210"
    )

    normal_customer.name = "Arun Updated"
    print("Regular Customer after modification:", normal_customer.name)

    # Frozen dataclass cannot be modified.
    try:
        data_customer.name = "Updated Name"
    except AttributeError:
        print("Frozen Dataclass: Modification not allowed")

    # NamedTuple cannot be modified.
    try:
        tuple_customer.name = "Updated Name"
    except AttributeError:
        print("NamedTuple: Modification not allowed")

    print("\n--- Hashability Test ---")

    print("Frozen Dataclass hashable:", isinstance(hash(data_customer), int))
    print("NamedTuple hashable      :", isinstance(hash(tuple_customer), int))

    print("\n--- Memory Comparison ---")

    # Includes the instance and its attribute dictionary.
    dataclass_memory: int = (
        sys.getsizeof(data_customer)
        + sys.getsizeof(data_customer.__dict__)
    )

    # NamedTuple is tuple-based.
    namedtuple_memory: int = sys.getsizeof(tuple_customer)

    print(
        f"Dataclass approximate memory: "
        f"{dataclass_memory} bytes"
    )

    print(
        f"NamedTuple approximate memory: "
        f"{namedtuple_memory} bytes"
    )

    print(
        "Note: Memory values depend on the Python version "
        "and system."
    )



# --------------------------------------------------
# 11. STRING IMMUTABILITY AND INTERNING
# --------------------------------------------------

def demonstrate_strings() -> None:

    original: str = "  Customer Master  "

    print("\n========== STRING HANDLING ==========")

    print("Original string :", repr(original))

    cleaned: str = original.strip()

    print("Cleaned string  :", repr(cleaned))

    print("Original remains:", repr(original))

    first_name, last_name = StringCleaner.clean_name(
        "  Arun     Kumar  "
    )

    print("First name      :", first_name)
    print("Last name       :", last_name)

    print(
        "Normalized email:",
        StringCleaner.normalize_text(" ARUN@EXAMPLE.COM ")
    )

    print(
        "Masked phone    :",
        StringCleaner.mask_phone("+91 9876543210")
    )

    # Demonstrate object identity.
    text1: str = "".join(["customer", "_master"])
    text2: str = "".join(["customer", "_master"])

    print("\n========== STRING IDENTITY ==========")

    print("Before interning, same object:", text1 is text2)
    print("ID of text1:", id(text1))
    print("ID of text2:", id(text2))

    # Explicitly intern both strings.
    interned1: str = sys.intern(text1)
    interned2: str = sys.intern(text2)

    print("After interning, same object :", interned1 is interned2)
    print("ID of interned1:", id(interned1))
    print("ID of interned2:", id(interned2))


# --------------------------------------------------
# 12. MAIN PROGRAM
# --------------------------------------------------

def main() -> None:

    print("COMPANY:", COMPANY_NAME)

    # Create customer records from three channels.
    crm_records: list[Customer] = [
        Customer(
            "Arun Kumar",
            "ARUN@example.com",
            "9876543210"
        ),

        Customer(
            "Arun K",
            " arun@EXAMPLE.com ",
            "9876543210"
        ),

        Customer(
            "Priya Sharma",
            "priya@example.com",
            "9123456780"
        ),

        Customer(
            "Rahul Das",
            "rahul@example.com",
            "9988776655"
        ),

        Customer(
            "Priya S",
            " PRIYA@EXAMPLE.COM ",
            "9123456780"
        )
    ]

    print("\n========== CUSTOMER RECORDS ==========")

    for customer in crm_records:
        print(customer)

    # Remove duplicates using a set.
    unique_customers: set[Customer] = set(crm_records)

    print("\n========== DE-DUPLICATION ==========")

    print("Original record count:", len(crm_records))
    print("Unique customer count:", len(unique_customers))
    print("Duplicates removed   :", len(crm_records) - len(unique_customers))

    for customer in sorted(
        unique_customers,
        key=lambda item: item.email
    ):
        print(repr(customer))

    # Class method demonstration.
    print("\n========== CSV CONSTRUCTION ==========")

    csv_customer: Customer = CustomerFactory.from_csv_line(
        "Meera Nair, MEERA@example.com, 9876501234"
    )

    print("Created customer:", csv_customer)

    print(
        "Valid email:",
        CustomerFactory.is_valid_email("meera@example.com")
    )

    print(
        "Invalid email:",
        CustomerFactory.is_valid_email("invalid-email")
    )

    # Protocol demonstration.
    print("\n========== NOTIFICATION DEMONSTRATION ==========")

    email_notifier = EmailNotifier()
    sms_notifier = SmsNotifier()

    notify_customer(
        email_notifier,
        "arun@example.com",
        "Your customer record is updated."
    )

    notify_customer(
        sms_notifier,
        "9876543210",
        "Your customer record is updated."
    )

    # Dataclass and NamedTuple comparison.
    compare_value_objects()

    # String operations.
    demonstrate_strings()


if __name__ == "__main__":
    main()
