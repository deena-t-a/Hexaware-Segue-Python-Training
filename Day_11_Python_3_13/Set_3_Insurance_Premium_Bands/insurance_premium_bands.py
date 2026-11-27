"""Set 3 - Insurance Premium Bands (Python 3.13)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Applicant:
    applicant_id: str
    name: str
    age: int
    smoker: bool
    weight_kg: float
    height_m: float
    policy_term: int  # in years (e.g., 10, 15, 20, 30)
    has_active_fraud_flag: bool = False


def calculate_bmi(weight_kg: float, height_m: float) -> float:
    """Calculate BMI = weight_kg / (height_m ** 2)."""
    if height_m <= 0:
        raise ValueError("Height must be greater than zero.")
    if weight_kg <= 0:
        raise ValueError("Weight must be greater than zero.")
    return weight_kg / (height_m ** 2)


def classify_bmi_and_loading(bmi: float) -> tuple[str, float]:
    """Classify BMI and assign loading percentage using nested if statements."""
    category: str
    loading_pct: float

    if bmi < 18.5:
        category = "underweight"
        if bmi < 16.0:
            loading_pct = 0.10   # 10% loading for severe underweight
        else:
            loading_pct = 0.05   # 5% loading for mild/moderate underweight
    else:
        if bmi < 25.0:
            category = "normal"
            if 20.0 <= bmi <= 23.0:
                loading_pct = 0.0    # 0% loading in optimal normal band
            else:
                loading_pct = 0.02   # 2% slight loading near normal boundaries
        else:
            if bmi < 30.0:
                category = "overweight"
                if bmi < 27.5:
                    loading_pct = 0.12   # 12% loading lower overweight
                else:
                    loading_pct = 0.18   # 18% loading upper overweight
            else:
                category = "obese"
                if bmi < 35.0:
                    loading_pct = 0.25   # 25% loading Class I obesity
                else:
                    loading_pct = 0.35   # 35% loading Class II/III obesity

    return category, loading_pct


def get_base_premium(age: int, policy_term: int) -> float:
    """Determine base annual premium using match/case with guards (case x if ...)."""
    if age < 18 or age > 75:
        raise ValueError(f"Age {age} is outside insurable range (18-75).")
    if policy_term <= 0:
        raise ValueError(f"Policy term {policy_term} must be positive.")

    age_group: tuple[int, int] = (age, policy_term)
    base_rate: float

    match age_group:
        case (a, term) if a < 25 and term <= 15:
            base_rate = 400.0
        case (a, term) if a < 25 and term > 15:
            base_rate = 450.0
        case (a, term) if 25 <= a <= 40 and term <= 15:
            base_rate = 520.0
        case (a, term) if 25 <= a <= 40 and term > 15:
            base_rate = 600.0
        case (a, term) if 41 <= a <= 55 and term <= 15:
            base_rate = 780.0
        case (a, term) if 41 <= a <= 55 and term > 15:
            base_rate = 900.0
        case (a, term) if a > 55 and term <= 15:
            base_rate = 1150.0
        case (a, term) if a > 55 and term > 15:
            base_rate = 1350.0
        case _:
            raise ValueError(f"Unhandled age/term combination: {age_group}")

    return base_rate


def is_eligible(applicant: Applicant) -> bool:
    """Check basic eligibility rules using comparison and logical operators."""
    return (
        (18 <= applicant.age <= 75)
        and (applicant.height_m > 0.5)
        and (applicant.weight_kg > 20.0)
        and (5 <= applicant.policy_term <= 40)
        and (not applicant.has_active_fraud_flag)
    )


def calculate_final_premium(applicant: Applicant) -> dict[str, float | str | bool]:
    """Calculate final premium using arithmetic, comparison, and logical operators.

    Precedence Documentation:
    1. Expression A (BMI Loading):
       `bmi_adjustment = base_premium * bmi_loading`
       - `*` (multiplication) has higher precedence than `+` / `-`, so `base_premium * bmi_loading`
         evaluates before any addition or subtraction.
    2. Expression B (Smoker & Long-Term Discount Flag - boolean/comparison/logical):
       `smoker_surcharge_rate = 0.30 if applicant.smoker and applicant.policy_term >= 15 else (0.20 if applicant.smoker else 0.0)`
       - Comparison (`>=`) and identity/equality have higher precedence than `and`, which has higher
         precedence than `or`. Thus `applicant.policy_term >= 15` is evaluated first, then combined
         with `applicant.smoker` via `and`.
    3. Expression C (Final Premium Formula):
       `final_premium = base_premium + base_premium * bmi_loading + base_premium * smoker_surcharge_rate - discount_flag * 25.0`
       - `*` runs before `+` and `-`; `+` and `-` then execute left-to-right.
    """
    if not is_eligible(applicant):
        raise ValueError(f"Applicant {applicant.applicant_id} ({applicant.name}) is ineligible.")

    bmi: float = calculate_bmi(applicant.weight_kg, applicant.height_m)
    bmi_category, bmi_loading = classify_bmi_and_loading(bmi)
    base_premium: float = get_base_premium(applicant.age, applicant.policy_term)

    # Comparison (>=) binds tighter than logical `and`
    long_term_smoker: bool = applicant.smoker and applicant.policy_term >= 15
    smoker_rate: float = 0.30 if long_term_smoker else (0.20 if applicant.smoker else 0.0)

    # Qualify for a $25 wellness credit when non-smoker, normal BMI, and term >= 10
    qualifies_wellness: bool = (not applicant.smoker) and (bmi_category == "normal") and (applicant.policy_term >= 10)
    wellness_credit: float = 25.0 if qualifies_wellness else 0.0

    # Multiplication (`*`) has higher precedence than `+` and `-`
    final_premium: float = (
        base_premium
        + base_premium * bmi_loading
        + base_premium * smoker_rate
        - wellness_credit
    )

    return {
        "applicant_id": applicant.applicant_id,
        "name": applicant.name,
        "age": applicant.age,
        "smoker": applicant.smoker,
        "bmi": bmi,
        "bmi_category": bmi_category,
        "bmi_loading_pct": bmi_loading * 100.0,
        "policy_term": applicant.policy_term,
        "base_premium": base_premium,
        "smoker_surcharge_pct": smoker_rate * 100.0,
        "wellness_credit": wellness_credit,
        "final_premium": final_premium,
    }


def validate_batch(applicants: list[Applicant]) -> bool:
    """Validate all applicants using a for loop, break on first invalid, else when all valid."""
    for app in applicants:
        if not is_eligible(app):
            print(f"[BATCH CHECK STOPPED] Ineligible applicant found: {app.applicant_id} - {app.name} (Age={app.age}, Fraud={app.has_active_fraud_flag})")
            break
    else:
        print("[BATCH CHECK PASSED] All applicants in the batch are eligible.")
        return True
    return False


def parse_int_field(raw_value: str, field_name: str) -> int | None:
    """Demonstrate handling string-to-int and empty-input conversion errors."""
    if raw_value is None or raw_value.strip() == "":
        print(f"  -> Empty input for '{field_name}': int('') raises ValueError; returning None.")
        return None
    try:
        return int(raw_value.strip())
    except ValueError as exc:
        print(f"  -> Non-integer string '{raw_value}' for '{field_name}': {type(exc).__name__} ({exc}); returning None.")
        return None


def get_eight_applicants() -> list[Applicant]:
    """Return a sample list of eight applicants covering bands, BMI classes, and edge cases."""
    return [
        Applicant("APP-01", "Ananya Rao", 22, False, 54.0, 1.72, 15),
        Applicant("APP-02", "Vikram Nair", 24, True, 68.0, 1.75, 20),
        Applicant("APP-03", "Meera Krishnan", 32, False, 64.0, 1.68, 20),
        Applicant("APP-04", "Rohan Deshmukh", 38, True, 82.0, 1.74, 15),
        Applicant("APP-05", "Kavita Iyer", 46, False, 78.0, 1.65, 20),
        Applicant("APP-06", "Suresh Menon", 52, True, 96.0, 1.70, 10),
        Applicant("APP-07", "Deepak Verma", 61, False, 72.0, 1.73, 15),
        Applicant("APP-08", "Nandini Bose", 67, False, 44.0, 1.68, 20),
    ]


def print_applicant_report(applicants: list[Applicant]) -> None:
    """Print detailed premium breakdown for all eight applicants."""
    print("=" * 108)
    print(f"{'INSURANCE PREMIUM BANDS - EIGHT APPLICANT REPORT':^108}")
    print("=" * 108)
    print(
        f"{'ID':<8} {'Name':<16} {'Age':>3} {'Smk':>3} {'Term':>4} "
        f"{'BMI':>6} {'BMI Class':<11} {'Load%':>6} {'Base':>8} {'Smk%':>6} {'Cred':>6} {'Final':>9}"
    )
    print("-" * 108)

    for app in applicants:
        res = calculate_final_premium(app)
        smk_label = "Y" if app.smoker else "N"
        print(
            f"{str(res['applicant_id']):<8} "
            f"{str(res['name']):<16} "
            f"{int(res['age']):>3} "
            f"{smk_label:>3} "
            f"{int(res['policy_term']):>4} "
            f"{float(res['bmi']):>6.2f} "
            f"{str(res['bmi_category']):<11} "
            f"{float(res['bmi_loading_pct']):>6.1f} "
            f"{float(res['base_premium']):>8.2f} "
            f"{float(res['smoker_surcharge_pct']):>6.1f} "
            f"{float(res['wellness_credit']):>6.2f} "
            f"{float(res['final_premium']):>9.2f}"
        )
    print("=" * 108)


def demonstrate_type_conversion_cases() -> None:
    """Show interpreter behavior for empty input, non-numeric strings, and valid strings."""
    print("\n--- Type Conversion & Edge-Case Handling ---")
    test_inputs: list[tuple[str, str]] = [
        ("", "age"),
        ("   ", "policy_term"),
        ("thirty", "age"),
        ("25.5", "policy_term"),
        (" 42 ", "age"),
    ]
    for raw, field in test_inputs:
        parsed = parse_int_field(raw, field)
        print(f"Input={raw!r} (field={field}) -> parsed={parsed!r}")


if __name__ == "__main__":
    eight_apps = get_eight_applicants()
    validate_batch(eight_apps)
    print_applicant_report(eight_apps)

    # Demonstrate break vs else on a batch containing an ineligible applicant
    batch_with_ineligible = eight_apps[:3] + [
        Applicant("APP-99", "Invalid Case", 16, False, 50.0, 1.70, 10)
    ] + eight_apps[4:]
    print("\n--- Batch Validation With Ineligible Applicant ---")
    validate_batch(batch_with_ineligible)

    demonstrate_type_conversion_cases()
