
# VEHICLE RENTAL SYSTEM

## 1. Project Overview

The Vehicle Rental System is a Python application developed for a car-rental company that rents cars, bikes and vans.

The application calculates rental charges based on the number of rental days and applies vehicle-specific late fees. It also maintains customer and vehicle information, generates bills and calculates total rental revenue.

## 2. Objectives

- Create a VehicleType enumeration.
- Implement an abstract Vehicle class.
- Demonstrate abstraction and inheritance.
- Implement Car, Bike and Van subclasses.
- Apply encapsulation using private attributes and properties.
- Demonstrate composition using Rental, Vehicle and Customer classes.
- Store active rentals in a list.
- Calculate total revenue using a single loop.
- Separate rental management, billing and reporting responsibilities.

## 3. Technologies Used

- Programming Language: Python 3.13
- Concepts: Classes, Objects, Enum, Abstract Classes, Inheritance, Encapsulation, Composition, Polymorphism and Lists.
- Modules: abc and enum

## 4. Project Files

| File | Description |
|---|---|
| vehicle_rental.py | Main Python source code |
| sample_output.txt | Sample program output |
| README.md | Project documentation |
| requirements.txt | Project dependencies |
| class_diagram.md | UML class diagram |
| test_cases.md | Test scenarios and expected results |

## 5. Vehicle Rental Rates

The following illustrative rates are used:

| Vehicle | Daily Rate | Late Fee per Day |
|---|---:|---:|
| Car | Rs. 2,500 | Rs. 500 |
| Bike | Rs. 800 | Rs. 100 |
| Van | Rs. 4,000 | Rs. 800 |

Rental Amount = (Daily Rate × Rental Days) + Late Fee

Late Fee = Late Days × Vehicle Late Fee per Day

## 6. Object-Oriented Programming Concepts

### Abstraction
Vehicle is an abstract class containing abstract methods daily_rate(), late_fee() and get_vehicle_type().

### Inheritance
Car, Bike and Van inherit common attributes and properties from Vehicle.

### Encapsulation
The registration number and mileage are stored using double-underscore attributes and accessed through properties.

### Polymorphism
Each vehicle subclass implements its own daily rate and late-fee calculations. The rental manager processes all vehicle types using the same rental interface.

### Composition
Rental contains a Vehicle object and a Customer object. This represents a HAS-A relationship.

### Single Responsibility Principle
The original God class is divided into separate classes:
- Rental: manages rental information and rental amount calculation.
- BillingService: generates billing details.
- RentalManager: stores rentals and calculates revenue.
- ReportPrinter: displays rental reports.

Each class has a focused responsibility, making the application easier to maintain and extend.

## 7. How to Run the Project

### Step 1: Create a virtual environment

```bash
python -m venv venv
```

### Step 2: Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the application

```bash
python vehicle_rental.py
```

## 8. Expected Result

The application displays:
- Rental details for cars, bikes and vans.
- Customer information.
- Vehicle registration numbers.
- Rental charges and late fees.
- Individual billing details.
- Total number of rentals.
- Total rental revenue.

## 9. Conclusion

The Vehicle Rental System demonstrates important object-oriented programming concepts in Python. It uses abstraction, inheritance, encapsulation, polymorphism and composition to create a structured rental application. Separating rental management, billing and reporting also improves code organization and maintainability.
