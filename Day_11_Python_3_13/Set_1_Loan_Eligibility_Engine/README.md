# Loan Eligibility Engine — Day 11, Set 1

## Requirements
- Python 3.13
- VS Code or another Python editor
- No third-party packages

## Create and activate a virtual environment

Windows PowerShell:
```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
```

Windows Command Prompt:
```cmd
py -3.13 -m venv venv
venv\Scripts\activate.bat
```

macOS/Linux:
```bash
python3.13 -m venv venv
source venv/bin/activate
```

## Run
```bash
python main.py
```

Default daily approval limit is 3. To choose another limit:
```bash
python main.py --limit 5
```

## Business assumptions used
- Eligible age: 21 through 60, inclusive.
- Total EMI burden = existing EMI + proposed EMI.
- Total EMI burden must be at most 40% of monthly income.
- Credit score must be 300–900; 650 is the minimum passing band.
- Credit bands: Excellent 750–900, Good 700–749, Fair 650–699, Poor below 650.
- Employment types accepted: salaried and self-employed.
- Self-employed applicants must have monthly income of at least 25,000.
- Maximum existing loan count: 2.
- All six checks must pass for approval.

These are illustrative assignment rules, not real lending policy.

## Assignment mapping
1. `venv` setup instructions, type hints and f-strings are included.
2. `evaluate_applicant()` implements age, EMI ratio, credit band, employment, existing-loan and final-decision rules using if/elif and nested conditions.
3. `match/case` maps credit band to interest rate and loan product.
4. `process_applicants()` processes the ten-record list, uses `continue` for invalid records, `break` at the approval limit and `for-else` when the loop completes normally.
5. `main.py` prints a decision table. Validation catches zero/negative income, negative age and out-of-range credit score.

## Note about validation
Invalid records are skipped before financial calculations. This prevents division by zero and prevents invalid scores or ages from being treated as normal applicants.
