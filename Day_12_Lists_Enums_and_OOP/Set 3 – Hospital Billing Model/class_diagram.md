
# WRONG USE OF INHERITANCE AND COMPOSITION-BASED ALTERNATIVE

## 1. Wrong Use of Inheritance

Suppose we create an OutPatientVisit class that inherits from Patient:

```python
class OutPatientVisit(Patient):
    pass
```

This is an incorrect design because an outpatient visit IS NOT a patient.

A Patient represents a person, whereas an OutPatientVisit represents a hospital service or encounter. They have different responsibilities and properties.

Using inheritance here creates an unnecessary relationship.

## 2. Composition-Based Alternative

Instead, the Visit class should contain Patient and Doctor objects.

```python
class Visit:
    def __init__(self, visit_id, patient, doctor):
        self.visit_id = visit_id
        self.patient = patient
        self.doctor = doctor
```

Now:
- A Visit HAS-A Patient.
- A Visit HAS-A Doctor.

The Visit class uses these objects without inheriting from them.

## 3. Comparison

| Inheritance | Composition |
|---|---|
| Represents an IS-A relationship | Represents a HAS-A relationship |
| Used for specialized classes | Used to combine independent objects |
| Example: OutPatientVisit inherits Visit | Example: Visit contains Patient |
| Shares common behavior from a parent | Reuses objects through references |

## 4. Conclusion

Inheritance is appropriate when OutPatientVisit, InPatientVisit and EmergencyVisit inherit from the common Visit class.

Composition is appropriate when a Visit needs Patient and Doctor objects.

This design improves flexibility, reduces unnecessary dependencies and makes the hospital billing application easier to maintain.
```

## 9. Final submission checklist

- [ ] `hospital_billing.py` – Complete Python source code
- [ ] `sample_output.txt` – Console output
- [ ] `README.md` – Project documentation
- [ ] `requirements.txt` – Dependencies
- [ ] `class_diagram.md` – UML diagram and composition explanation
- [ ] `test_cases.md` – Test cases with expected results

<badge color="success">All 5 tasks covered</badge>

