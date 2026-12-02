
# INSURANCE POLICY HIERARCHY

## 1. Project Overview

The Insurance Policy Hierarchy is a Python application developed to demonstrate object-oriented programming concepts using an insurance management scenario.

The application manages different types of insurance policies, calculates premiums, maintains policy statuses, and generates collection reports.

## 2. Objectives

- Implement an abstract base class using the ABC module.
- Demonstrate inheritance and runtime polymorphism.
- Use encapsulation through properties and validation.
- Define policy statuses using Enum.
- Store multiple policy objects in a list.
- Use a nested list to represent monthly regional premium collections.
- Demonstrate composition through a customer portfolio.
- Apply the Open/Closed Principle by adding a new HomePolicy class without modifying existing policy classes.

## 3. Technologies Used

- Programming Language: Python 3.13
- Concepts: Lists, Nested Lists, Enum, Classes and Objects, Encapsulation, Inheritance, Polymorphism, Abstract Base Classes and Composition.
- Modules: abc and enum

## 4. Project Files

| File Name | Description |
|---|---|
| insurance.py | Main Python source code containing all policy classes and program logic. |
| sample_output.txt | Sample console output produced by the application. |
| README.md | Project description and execution instructions. |
| requirements.txt | Lists external dependencies required by the project. |
| class_diagram.md | UML class diagram representing the application structure. |
| test_cases.md | Test scenarios and expected results. |

## 5. Policy Types

The application supports four policy types:

1. Motor Policy
2. Health Policy
3. Travel Policy
4. Home Policy

Each policy class implements its own premium calculation method.

## 6. OOP Concepts Implemented

### Abstraction
The Policy class is an abstract base class. It defines the calculate_premium() method that must be implemented by its subclasses.

### Encapsulation
The policy number is protected through a property and setter method. Validation is performed before assigning a policy number.

### Inheritance
MotorPolicy, HealthPolicy, TravelPolicy and HomePolicy inherit from the Policy base class.

### Polymorphism
A single report loop calls calculate_premium() for different policy objects. Python selects the appropriate subclass implementation at runtime.

### Composition
The CustomerPortfolio class contains a collection of Policy objects.

### Open/Closed Principle
HomePolicy is introduced as a new subclass without modifying the existing policy classes. This demonstrates that the system can be extended without changing existing functionality.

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

### Step 4: Execute the program

```bash
python insurance.py
```

## 8. Expected Output

The program displays:

- Insurance policy details.
- Policy status.
- Premium calculated for each policy.
- Total premium amount.
- Regional monthly premium collection.
- Row totals and column totals.

Refer to sample_output.txt for the sample console output.

## 9. Conclusion

The Insurance Policy Hierarchy demonstrates the practical implementation of Python object-oriented programming concepts. It provides a reusable and extensible structure for managing different insurance policy types while demonstrating abstraction, encapsulation, inheritance, polymorphism, composition and the Open/Closed Principle.
