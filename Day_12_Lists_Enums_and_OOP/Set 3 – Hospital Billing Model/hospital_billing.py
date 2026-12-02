
from abc import ABC, abstractmethod
from enum import Enum


# --------------------------------------------------
# 1. ENUMERATION
# --------------------------------------------------

class VisitType(Enum):
    OUTPATIENT = "Outpatient"
    INPATIENT = "Inpatient"
    EMERGENCY = "Emergency"


# --------------------------------------------------
# 2. PATIENT CLASS
# --------------------------------------------------

class Patient:

    def __init__(self, patient_id: str, name: str, age: int):
        if not patient_id.strip():
            raise ValueError("Patient ID cannot be empty.")

        if not name.strip():
            raise ValueError("Patient name cannot be empty.")

        if age <= 0:
            raise ValueError("Age must be greater than zero.")

        self.patient_id: str = patient_id.strip().upper()
        self.name: str = name.strip()
        self.age: int = age

    def display_patient(self) -> str:
        return f"{self.patient_id} - {self.name}"


# --------------------------------------------------
# 3. DOCTOR CLASS
# --------------------------------------------------

class Doctor:

    def __init__(self, doctor_id: str, name: str, department: str):
        if not doctor_id.strip() or not name.strip():
            raise ValueError("Doctor ID and name are required.")

        if not department.strip():
            raise ValueError("Department cannot be empty.")

        self.doctor_id: str = doctor_id.strip().upper()
        self.name: str = name.strip()
        self.department: str = department.strip()

    def display_doctor(self) -> str:
        return f"{self.doctor_id} - Dr. {self.name}"


# --------------------------------------------------
# 4. ABSTRACT VISIT CLASS
# --------------------------------------------------

class Visit(ABC):

    def __init__(
        self,
        visit_id: str,
        patient: Patient,
        doctor: Doctor
    ):
        self.visit_id: str = visit_id
        self.patient: Patient = patient
        self.doctor: Doctor = doctor

    @property
    def patient_identifier(self) -> str:
        # Read-only property: no setter is provided.
        return self.patient.patient_id

    @abstractmethod
    def calculate_bill(self) -> float:
        pass

    @abstractmethod
    def get_visit_type(self) -> VisitType:
        pass

    def generate_invoice(self) -> str:
        return (
            f"Visit ID       : {self.visit_id}\n"
            f"Patient ID     : {self.patient_identifier}\n"
            f"Patient Name   : {self.patient.name}\n"
            f"Doctor         : {self.doctor.display_doctor()}\n"
            f"Department     : {self.doctor.department}\n"
            f"Visit Type     : {self.get_visit_type().value}\n"
            f"Total Bill     : Rs. {self.calculate_bill():.2f}"
        )


# --------------------------------------------------
# 5. OUTPATIENT VISIT
# --------------------------------------------------

class OutPatientVisit(Visit):

    def __init__(
        self,
        visit_id: str,
        patient: Patient,
        doctor: Doctor,
        consultation_fee: float,
        lab_charges: float
    ):
        super().__init__(visit_id, patient, doctor)

        if consultation_fee < 0 or lab_charges < 0:
            raise ValueError("Charges cannot be negative.")

        self.consultation_fee: float = consultation_fee
        self.lab_charges: float = lab_charges

    def calculate_bill(self) -> float:
        return self.consultation_fee + self.lab_charges

    def get_visit_type(self) -> VisitType:
        return VisitType.OUTPATIENT


# --------------------------------------------------
# 6. INPATIENT VISIT
# --------------------------------------------------

class InPatientVisit(Visit):

    def __init__(
        self,
        visit_id: str,
        patient: Patient,
        doctor: Doctor,
        days: int,
        daily_charge: float,
        treatment_charges: float
    ):
        super().__init__(visit_id, patient, doctor)

        if days <= 0:
            raise ValueError("Inpatient days must be positive.")

        if daily_charge < 0 or treatment_charges < 0:
            raise ValueError("Charges cannot be negative.")

        self.days: int = days
        self.daily_charge: float = daily_charge
        self.treatment_charges: float = treatment_charges

    def calculate_bill(self) -> float:
        return (
            self.days * self.daily_charge
            + self.treatment_charges
        )

    def get_visit_type(self) -> VisitType:
        return VisitType.INPATIENT


# --------------------------------------------------
# 7. EMERGENCY VISIT
# --------------------------------------------------

class EmergencyVisit(Visit):

    def __init__(
        self,
        visit_id: str,
        patient: Patient,
        doctor: Doctor,
        base_charge: float,
        surcharge_rate: float = 0.20
    ):
        super().__init__(visit_id, patient, doctor)

        if base_charge < 0:
            raise ValueError("Base charge cannot be negative.")

        if not 0 <= surcharge_rate <= 1:
            raise ValueError("Surcharge rate must be between 0 and 1.")

        self.base_charge: float = base_charge
        self.surcharge_rate: float = surcharge_rate

    def calculate_bill(self) -> float:
        surcharge: float = self.base_charge * self.surcharge_rate
        return self.base_charge + surcharge

    def get_visit_type(self) -> VisitType:
        return VisitType.EMERGENCY


# --------------------------------------------------
# 8. BILLING SERVICE
# --------------------------------------------------

class BillingService:

    def print_invoice(self, visit: Visit) -> None:
        print("\n========== HOSPITAL INVOICE ==========")
        print(visit.generate_invoice())


# --------------------------------------------------
# 9. HOSPITAL BILLING MANAGER
# --------------------------------------------------

class HospitalBillingManager:

    def __init__(self):
        self.visits: list[Visit] = []

    def add_visit(self, visit: Visit) -> None:
        self.visits.append(visit)

    def print_bill_summary(self) -> None:
        total_revenue: float = 0.0

        print("\n========== HOSPITAL BILL SUMMARY ==========")

        # One polymorphic loop handles all visit types.
        for visit in self.visits:
            amount: float = visit.calculate_bill()
            total_revenue += amount

            print(
                f"{visit.visit_id:<10} "
                f"{visit.patient.name:<18} "
                f"{visit.get_visit_type().value:<12} "
                f"Rs. {amount:>10.2f}"
            )

        print("-------------------------------------------")
        print(f"Total Visits   : {len(self.visits)}")
        print(f"Total Revenue  : Rs. {total_revenue:.2f}")


# --------------------------------------------------
# 10. DEPARTMENT-WISE MONTHLY TOTALS
# --------------------------------------------------

def department_monthly_totals() -> None:

    departments: list[str] = [
        "Cardiology",
        "Orthopedics",
        "Emergency"
    ]

    months: list[str] = [
        "January",
        "February",
        "March"
    ]

    # Each row represents a department.
    # Each column represents a month.
    collections: list[list[float]] = [
        [12000, 15000, 14000],
        [10000, 11000, 13000],
        [18000, 16000, 20000]
    ]

    print("\n========== DEPARTMENT COLLECTIONS ==========")

    print(f"{'Department':<15}", end="")

    for month in months:
        print(f"{month:>12}", end="")

    print(f"{'Row Total':>14}")

    column_totals: list[float] = [0.0] * len(months)

    for i in range(len(departments)):
        row_total: float = 0.0

        print(f"{departments[i]:<15}", end="")

        for j in range(len(months)):
            amount: float = collections[i][j]
            row_total += amount
            column_totals[j] += amount

            print(f"{amount:>12.2f}", end="")

        print(f"{row_total:>14.2f}")

    print("-" * 77)
    print(f"{'Column Total':<15}", end="")

    grand_total: float = 0.0

    for total in column_totals:
        print(f"{total:>12.2f}", end="")
        grand_total += total

    print(f"{grand_total:>14.2f}")


# --------------------------------------------------
# 11. MAIN PROGRAM
# --------------------------------------------------

def main() -> None:

    # Create patients.
    patient1 = Patient("P101", "Arun Kumar", 35)
    patient2 = Patient("P102", "Priya Sharma", 45)
    patient3 = Patient("P103", "Rahul Das", 28)

    # Create doctors.
    doctor1 = Doctor("D101", "Meena", "Cardiology")
    doctor2 = Doctor("D102", "Karthik", "Orthopedics")
    doctor3 = Doctor("D103", "Anitha", "Emergency")

    # Create visits.
    visit1 = OutPatientVisit(
        "V001",
        patient1,
        doctor1,
        800.0,
        1200.0
    )

    visit2 = InPatientVisit(
        "V002",
        patient2,
        doctor2,
        3,
        5000.0,
        4500.0
    )

    visit3 = EmergencyVisit(
        "V003",
        patient3,
        doctor3,
        3000.0,
        0.20
    )

    # Store visits in a list using the manager.
    manager = HospitalBillingManager()

    manager.add_visit(visit1)
    manager.add_visit(visit2)
    manager.add_visit(visit3)

    # Print individual invoices.
    billing = BillingService()

    for visit in manager.visits:
        billing.print_invoice(visit)

    # Print summary using one polymorphic loop.
    manager.print_bill_summary()

    # Print department-wise monthly totals.
    department_monthly_totals()


if __name__ == "__main__":
    main()
