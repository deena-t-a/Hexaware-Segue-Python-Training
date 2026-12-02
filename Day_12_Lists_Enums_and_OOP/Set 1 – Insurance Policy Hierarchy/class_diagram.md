
# UML CLASS DIAGRAM – INSURANCE POLICY HIERARCHY

```mermaid
classDiagram

    class PolicyStatus {
        <<enumeration>>
        DRAFT
        ACTIVE
        LAPSED
        CANCELLED
    }

    class Policy {
        <<abstract>>
        -_policy_number: str
        +policy_number: str
        +calculate_premium()* float
        +display() str
    }

    class MotorPolicy {
        -sum_insured: float
        -vehicle_age: int
        -vehicle_type: str
        +calculate_premium() float
    }

    class HealthPolicy {
        -sum_insured: float
        -age: int
        -dependants: int
        +calculate_premium() float
    }

    class TravelPolicy {
        -sum_insured: float
        -trip_days: int
        -high_risk: bool
        +calculate_premium() float
    }

    class HomePolicy {
        -sum_insured: float
        -property_age: int
        +calculate_premium() float
    }

    class CustomerPortfolio {
        -policies: list
        +add_policy(policy: Policy) void
        +generate_report() void
    }

    Policy <|-- MotorPolicy
    Policy <|-- HealthPolicy
    Policy <|-- TravelPolicy
    Policy <|-- HomePolicy

    CustomerPortfolio o-- Policy : contains
    Policy --> PolicyStatus : uses
```

## Explanation

1. Policy is the abstract base class containing common policy information and the abstract premium calculation method.
2. PolicyStatus is an enumeration that defines the four possible policy statuses.
3. MotorPolicy, HealthPolicy, TravelPolicy and HomePolicy inherit from Policy.
4. Each subclass provides its own implementation of calculate_premium().
5. CustomerPortfolio maintains a collection of Policy objects, demonstrating composition.
6. The relationship between Policy and its subclasses demonstrates inheritance and runtime polymorphism.
7. HomePolicy demonstrates the Open/Closed Principle because a new policy type can be added without changing the existing policy classes.
