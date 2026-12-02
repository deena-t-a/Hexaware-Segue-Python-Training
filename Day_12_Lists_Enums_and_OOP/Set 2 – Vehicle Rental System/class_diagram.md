
# UML CLASS DIAGRAM – VEHICLE RENTAL SYSTEM

```mermaid
classDiagram

    class VehicleType {
        <<enumeration>>
        CAR
        BIKE
        VAN
    }

    class Vehicle {
        <<abstract>>
        -__registration_number: str
        -__mileage: float
        +registration_number: str
        +mileage: float
        +daily_rate()* float
        +late_fee(days)* float
        +get_vehicle_type()* VehicleType
    }

    class Car {
        +daily_rate() float
        +late_fee(days) float
        +get_vehicle_type() VehicleType
    }

    class Bike {
        +daily_rate() float
        +late_fee(days) float
        +get_vehicle_type() VehicleType
    }

    class Van {
        +daily_rate() float
        +late_fee(days) float
        +get_vehicle_type() VehicleType
    }

    class Customer {
        +customer_id: str
        +name: str
        +display_customer() str
    }

    class Rental {
        +rental_id: str
        +vehicle: Vehicle
        +customer: Customer
        +rental_days: int
        +late_days: int
        +calculate_amount() float
    }

    class RentalManager {
        +rentals: list
        +add_rental(rental) void
        +calculate_total_revenue() float
    }

    class BillingService {
        +generate_bill(rental) str
    }

    class ReportPrinter {
        +print_rental_report(rentals) void
    }

    Vehicle <|-- Car
    Vehicle <|-- Bike
    Vehicle <|-- Van

    Vehicle --> VehicleType : identifies

    Rental o-- Vehicle : has a
    Rental o-- Customer : has a

    RentalManager o-- Rental : manages
    BillingService ..> Rental : generates bill
    ReportPrinter ..> Rental : displays
```

## Diagram Explanation

1. Vehicle is an abstract base class.
2. Car, Bike and Van inherit from Vehicle.
3. VehicleType identifies the type of vehicle.
4. Rental contains references to a Vehicle and a Customer.
5. RentalManager maintains the list of current rentals.
6. BillingService generates bills for rentals.
7. ReportPrinter displays rental information.

The diagram demonstrates inheritance, abstraction, composition and separation of responsibilities.
