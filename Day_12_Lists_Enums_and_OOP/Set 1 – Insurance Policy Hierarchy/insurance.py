
from abc import ABC, abstractmethod
from enum import Enum


# 1. Create PolicyStatus Enum
class PolicyStatus(Enum):
    DRAFT = "Draft"
    ACTIVE = "Active"
    LAPSED = "Lapsed"
    CANCELLED = "Cancelled"


# 2. Abstract Base Class
class Policy(ABC):

    def __init__(self, policy_number: str, holder_name: str,
                 sum_insured: float, status: PolicyStatus):

        self.policy_number = policy_number
        self.holder_name = holder_name
        self.sum_insured = sum_insured
        self.status = status

    # Encapsulation using property
    @property
    def policy_number(self) -> str:
        return self._policy_number

    @policy_number.setter
    def policy_number(self, value: str) -> None:
        cleaned: str = value.strip()

        if not cleaned:
            raise ValueError("Policy number cannot be empty")

        if not cleaned.isalnum():
            raise ValueError("Policy number must contain letters and digits only")

        self._policy_number = cleaned.upper()

    @abstractmethod
    def calculate_premium(self) -> float:
        pass

    def display(self) -> None:
        print(
            f"{self.policy_number:<12} "
            f"{self.holder_name:<16} "
            f"{self.__class__.__name__:<12} "
            f"{self.status.value:<10} "
            f"Rs. {self.calculate_premium():>10,.2f}"
        )


# 3. Motor Policy
class MotorPolicy(Policy):

    def __init__(self, policy_number: str, holder_name: str,
                 sum_insured: float, status: PolicyStatus,
                 vehicle_age: int, vehicle_type: str):

        super().__init__(policy_number, holder_name, sum_insured, status)

        self.vehicle_age = vehicle_age
        self.vehicle_type = vehicle_type

    def calculate_premium(self) -> float:

        age_factor: float = 1 + (self.vehicle_age * 0.03)

        type_factor: float = (
            1.2 if self.vehicle_type.lower() == "suv" else 1.0
        )

        return self.sum_insured * 0.025 * age_factor * type_factor


# 4. Health Policy
class HealthPolicy(Policy):

    def __init__(self, policy_number: str, holder_name: str,
                 sum_insured: float, status: PolicyStatus,
                 age: int, dependants: int):

        super().__init__(policy_number, holder_name, sum_insured, status)

        self.age = age
        self.dependants = dependants

    def calculate_premium(self) -> float:

        age_factor: float = 1 + max(0, self.age - 30) * 0.02

        dependant_charge: float = self.dependants * 750

        return self.sum_insured * 0.018 * age_factor + dependant_charge


# 5. Travel Policy
class TravelPolicy(Policy):

    def __init__(self, policy_number: str, holder_name: str,
                 sum_insured: float, status: PolicyStatus,
                 trip_days: int, destination_risk: str):

        super().__init__(policy_number, holder_name, sum_insured, status)

        self.trip_days = trip_days
        self.destination_risk = destination_risk

    def calculate_premium(self) -> float:

        risk_factor: float = (
            1.5 if self.destination_risk.lower() == "high" else 1.0
        )

        return (
            self.trip_days * 120 * risk_factor
            + self.sum_insured * 0.002
        )


# 6. New Home Policy
# Added without modifying the existing policy classes.
class HomePolicy(Policy):

    def __init__(self, policy_number: str, holder_name: str,
                 sum_insured: float, status: PolicyStatus,
                 property_age: int):

        super().__init__(policy_number, holder_name, sum_insured, status)

        self.property_age = property_age

    def calculate_premium(self) -> float:

        age_factor: float = 1 + self.property_age * 0.01

        return self.sum_insured * 0.0015 * age_factor


# 7. Composition: Customer Portfolio contains Policy objects
class CustomerPortfolio:

    def __init__(self, customer_name: str):

        self.customer_name = customer_name
        self.policies: list[Policy] = []

    def add_policy(self, policy: Policy) -> None:

        self.policies.append(policy)

    def total_premium(self) -> float:

        return sum(
            policy.calculate_premium()
            for policy in self.policies
        )


# 8. Single report loop – Runtime Polymorphism
def generate_report(policies: list[Policy]) -> None:

    print(f"\n{'INSURANCE POLICY PREMIUM REPORT':^72}")

    print(
        f"{'Policy No.':<12} "
        f"{'Holder':<16} "
        f"{'Policy Type':<12} "
        f"{'Status':<10} "
        f"{'Annual Premium':>15}"
    )

    print("-" * 72)

    total: float = 0.0

    for policy in policies:

        # Each subclass executes its own calculate_premium() method.
        policy.display()

        total += policy.calculate_premium()

    print("-" * 72)

    print(f"{'TOTAL ANNUAL PREMIUM':<54} Rs. {total:>12,.2f}")


# 9. Two-dimensional list – Regional Collection
def regional_collection() -> None:

    regions: list[str] = ["North", "South", "East", "West"]

    months: list[str] = ["January", "February", "March"]

    collections: list[list[float]] = [
        [125000, 132500, 128000],
        [148000, 151000, 149500],
        [98000, 102000, 99500],
        [110000, 115000, 112500]
    ]

    print(f"\n{'REGIONAL PREMIUM COLLECTION (Rs.)':^62}")

    print(
        f"{'Region':<14}"
        + "".join(f"{month:>12}" for month in months)
        + f"{'Row Total':>14}"
    )

    print("-" * 64)

    column_totals: list[float] = [0.0] * len(months)

    for region, row in zip(regions, collections):

        row_total: float = sum(row)

        print(
            f"{region:<14}"
            + "".join(f"{amount:>12,.2f}" for amount in row)
            + f"{row_total:>14,.2f}"
        )

        for index, amount in enumerate(row):

            column_totals[index] += amount

    print("-" * 64)

    grand_total: float = sum(column_totals)

    print(
        f"{'Column Total':<14}"
        + "".join(f"{amount:>12,.2f}" for amount in column_totals)
        + f"{grand_total:>14,.2f}"
    )


# 10. Main Driver Program
def main() -> None:

    print(f"INSURANCE POLICY HIERARCHY - Python 3.13")

    portfolio: CustomerPortfolio = CustomerPortfolio("Sample Customer")

    policies: list[Policy] = [

        MotorPolicy(
            "MTR1001", "Aarav Sharma", 800000,
            PolicyStatus.ACTIVE, 4, "car"
        ),

        MotorPolicy(
            "MTR1002", "Diya Kumar", 1200000,
            PolicyStatus.ACTIVE, 2, "suv"
        ),

        HealthPolicy(
            "HLT2001", "Ishaan Rao", 500000,
            PolicyStatus.ACTIVE, 35, 2
        ),

        HealthPolicy(
            "HLT2002", "Meera Nair", 1000000,
            PolicyStatus.LAPSED, 48, 1
        ),

        TravelPolicy(
            "TRV3001", "Kabir Das", 300000,
            PolicyStatus.ACTIVE, 12, "low"
        ),

        TravelPolicy(
            "TRV3002", "Sara Ali", 500000,
            PolicyStatus.DRAFT, 20, "high"
        ),

        HomePolicy(
            "HOM4001", "Rohan Iyer", 7500000,
            PolicyStatus.ACTIVE, 10
        ),

        HomePolicy(
            "HOM4002", "Tara Sen", 6000000,
            PolicyStatus.ACTIVE, 25
        )
    ]

    # Add all eight policies to the customer portfolio.
    for policy in policies:
        portfolio.add_policy(policy)

    # Generate common report.
    generate_report(portfolio.policies)

    print(
        f"\nPortfolio Total: "
        f"Rs. {portfolio.total_premium():,.2f}"
    )

    # Display regional collection totals.
    regional_collection()


if __name__ == "__main__":
    main()
