
from abc import ABC, abstractmethod
from enum import Enum


# --------------------------------------------------
# 1. ENUMERATION
# --------------------------------------------------

class VehicleType(Enum):
    CAR = "Car"
    BIKE = "Bike"
    VAN = "Van"


# --------------------------------------------------
# 2. ABSTRACT VEHICLE CLASS
# --------------------------------------------------

class Vehicle(ABC):

    def __init__(self, registration_number: str, mileage: float):
        self.__registration_number: str = ""
        self.__mileage: float = 0.0

        self.registration_number = registration_number
        self.mileage = mileage

    @property
    def registration_number(self) -> str:
        return self.__registration_number

    @registration_number.setter
    def registration_number(self, value: str) -> None:
        if not value.strip():
            raise ValueError("Registration number cannot be empty.")
        self.__registration_number = value.strip().upper()

    @property
    def mileage(self) -> float:
        return self.__mileage

    @mileage.setter
    def mileage(self, value: float) -> None:
        if value < 0:
            raise ValueError("Mileage cannot be negative.")
        self.__mileage = value

    @abstractmethod
    def daily_rate(self) -> float:
        pass

    @abstractmethod
    def late_fee(self, days: int) -> float:
        pass

    @abstractmethod
    def get_vehicle_type(self) -> VehicleType:
        pass


# --------------------------------------------------
# 3. VEHICLE SUBCLASSES
# --------------------------------------------------

class Car(Vehicle):

    def daily_rate(self) -> float:
        return 2500.0

    def late_fee(self, days: int) -> float:
        return days * 500.0

    def get_vehicle_type(self) -> VehicleType:
        return VehicleType.CAR


class Bike(Vehicle):

    def daily_rate(self) -> float:
        return 800.0

    def late_fee(self, days: int) -> float:
        return days * 100.0

    def get_vehicle_type(self) -> VehicleType:
        return VehicleType.BIKE


class Van(Vehicle):

    def daily_rate(self) -> float:
        return 4000.0

    def late_fee(self, days: int) -> float:
        return days * 800.0

    def get_vehicle_type(self) -> VehicleType:
        return VehicleType.VAN


# --------------------------------------------------
# 4. CUSTOMER CLASS
# --------------------------------------------------

class Customer:

    def __init__(self, customer_id: str, name: str):
        if not customer_id.strip() or not name.strip():
            raise ValueError("Customer ID and name are required.")

        self.customer_id: str = customer_id.strip().upper()
        self.name: str = name.strip()

    def display_customer(self) -> str:
        return f"{self.customer_id} - {self.name}"


# --------------------------------------------------
# 5. RENTAL CLASS - COMPOSITION
# --------------------------------------------------

class Rental:

    def __init__(
        self,
        rental_id: str,
        vehicle: Vehicle,
        customer: Customer,
        rental_days: int,
        late_days: int = 0
    ):
        if rental_days <= 0:
            raise ValueError("Rental days must be greater than zero.")

        if late_days < 0:
            raise ValueError("Late days cannot be negative.")

        self.rental_id: str = rental_id
        self.vehicle: Vehicle = vehicle
        self.customer: Customer = customer
        self.rental_days: int = rental_days
        self.late_days: int = late_days

    def calculate_amount(self) -> float:
        rental_cost: float = (
            self.vehicle.daily_rate() * self.rental_days
        )

        late_charge: float = self.vehicle.late_fee(self.late_days)

        return rental_cost + late_charge


# --------------------------------------------------
# 6. BILLING SERVICE
# --------------------------------------------------

class BillingService:

    def generate_bill(self, rental: Rental) -> str:
        vehicle: Vehicle = rental.vehicle

        rental_cost: float = (
            vehicle.daily_rate() * rental.rental_days
        )

        late_charge: float = vehicle.late_fee(rental.late_days)

        total: float = rental_cost + late_charge

        return (
            f"Rental ID: {rental.rental_id}\n"
            f"Customer: {rental.customer.display_customer()}\n"
            f"Vehicle: {vehicle.get_vehicle_type().value}\n"
            f"Registration: {vehicle.registration_number}\n"
            f"Rental Days: {rental.rental_days}\n"
            f"Late Days: {rental.late_days}\n"
            f"Rental Cost: Rs. {rental_cost:.2f}\n"
            f"Late Fee: Rs. {late_charge:.2f}\n"
            f"Total Amount: Rs. {total:.2f}"
        )


# --------------------------------------------------
# 7. RENTAL MANAGER
# --------------------------------------------------

class RentalManager:

    def __init__(self):
        self.rentals: list[Rental] = []

    def add_rental(self, rental: Rental) -> None:
        self.rentals.append(rental)

    def calculate_total_revenue(self) -> float:
        total_revenue: float = 0.0

        # One loop handles every vehicle type.
        for rental in self.rentals:
            total_revenue += rental.calculate_amount()

        return total_revenue


# --------------------------------------------------
# 8. REPORT PRINTER
# --------------------------------------------------

class ReportPrinter:

    def print_rental_report(self, rentals: list[Rental]) -> None:
        print("\n========== VEHICLE RENTAL REPORT ==========")

        # A single loop processes all vehicle types.
        for rental in rentals:
            print("\n-------------------------------------------")
            print(f"Rental ID       : {rental.rental_id}")
            print(f"Customer        : {rental.customer.name}")
            print(
                f"Vehicle Type    : "
                f"{rental.vehicle.get_vehicle_type().value}"
            )
            print(
                f"Registration No : "
                f"{rental.vehicle.registration_number}"
            )
            print(f"Rental Days     : {rental.rental_days}")
            print(f"Late Days       : {rental.late_days}")
            print(
                f"Daily Rate      : "
                f"Rs. {rental.vehicle.daily_rate():.2f}"
            )
            print(
                f"Late Fee        : "
                f"Rs. {rental.vehicle.late_fee(rental.late_days):.2f}"
            )
            print(
                f"Rental Amount   : "
                f"Rs. {rental.calculate_amount():.2f}"
            )

        print("-------------------------------------------")


# --------------------------------------------------
# 9. MAIN PROGRAM
# --------------------------------------------------

def main() -> None:

    # Create customers.
    customer1 = Customer("C101", "Arun Kumar")
    customer2 = Customer("C102", "Priya Sharma")
    customer3 = Customer("C103", "Rahul Das")

    # Create vehicles.
    car1 = Car("TN01AB1234", 15000.0)
    bike1 = Bike("TN02CD5678", 8000.0)
    van1 = Van("TN03EF9012", 25000.0)

    # Create rentals.
    rental1 = Rental(
        "R001", car1, customer1, 3, 1
    )

    rental2 = Rental(
        "R002", bike1, customer2, 2, 2
    )

    rental3 = Rental(
        "R003", van1, customer3, 4, 0
    )

    # Store current rentals in a list.
    manager = RentalManager()

    manager.add_rental(rental1)
    manager.add_rental(rental2)
    manager.add_rental(rental3)

    # Generate individual rental reports.
    printer = ReportPrinter()
    printer.print_rental_report(manager.rentals)

    # Generate a bill for each rental.
    billing = BillingService()

    print("\n========== BILLING DETAILS ==========")

    for rental in manager.rentals:
        print("\n" + billing.generate_bill(rental))

    # Calculate total revenue using one loop.
    total_revenue: float = manager.calculate_total_revenue()

    print("\n========== REVENUE SUMMARY ==========")
    print(f"Total Rentals : {len(manager.rentals)}")
    print(f"Total Revenue : Rs. {total_revenue:.2f}")


if __name__ == "__main__":
    main()
