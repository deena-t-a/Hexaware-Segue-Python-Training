# Day 11 – Python 3.13
# Set 1 – Loan Eligibility Engine
## Test Inputs and Expected Decisions

### 1. Objective

The purpose of this test document is to validate the Loan Eligibility Engine using ten applicant records.

Each applicant is evaluated based on the following parameters:

1. Age
2. Monthly income
3. Credit score
4. Employment type
5. Proposed monthly EMI
6. Existing monthly EMI
7. Number of existing loans

The application generates an APPROVED, REJECTED, or INVALID result based on the defined business rules.

### 2. Business Rules

| Rule | Condition | Expected result |
|---|---|---|
| Age eligibility | Age between 21 and 60 | PASS |
| Income-to-EMI ratio | Total EMI must be ≤ 40% of monthly income | PASS |
| Credit score | Credit score ≥ 650 | PASS |
| Employment type | Salaried or self-employed | PASS |
| Self-employed income | Monthly income ≥ ₹25,000 | PASS |
| Existing loans | Maximum 2 existing loans | PASS |
| Final decision | All eligibility conditions must pass | APPROVED |

**Credit Score Classification**

| Credit Score | Category | Interest Rate | Loan Product |
|---|---|---:|---|
| 750–900 | Excellent | 8.5% | Premium Loan |
| 700–749 | Good | 10% | Standard Loan |
| 650–699 | Fair | 12% | Basic Loan |
| Below 650 | Poor | 0% | No Loan |

**EMI Ratio Formula**

Total EMI = Existing EMI + Proposed EMI

EMI Ratio = (Total EMI / Monthly Income) × 100

Maximum permitted EMI ratio = 40%.

### 3. Test Input Data

The following ten applicant records are used to test the application.

| ID | Name | Age | Monthly Income (₹) | Credit Score | Employment Type | Proposed EMI (₹) | Existing EMI (₹) | Existing Loans |
|---:|---|---:|---:|---:|---|---:|---:|---:|
| 101 | Ananya | 30 | 60,000 | 780 | Salaried | 15,000 | 5,000 | 1 |
| 102 | Bharath | 45 | 80,000 | 720 | Salaried | 18,000 | 7,000 | 2 |
| 103 | Charan | 19 | 45,000 | 760 | Salaried | 8,000 | 2,000 | 0 |
| 104 | Divya | 38 | 50,000 | 680 | Self-employed | 12,000 | 5,000 | 1 |
| 105 | Eshan | 52 | 70,000 | 620 | Salaried | 10,000 | 5,000 | 1 |
| 106 | Farah | 29 | 0 | 750 | Salaried | 5,000 | 0 | 0 |
| 107 | Gokul | -5 | 55,000 | 710 | Salaried | 10,000 | 3,000 | 1 |
| 108 | Harini | 35 | 90,000 | 950 | Salaried | 15,000 | 5,000 | 1 |
| 109 | Irfan | 41 | 40,000 | 660 | Self-employed | 12,000 | 5,000 | 3 |
| 110 | Janani | 33 | 50,000 | 730 | Student | 8,000 | 2,000 | 0 |

### 4. Expected Decisions

| ID | Applicant | EMI Ratio | Expected Decision | Reason |
|---:|---|---:|---|---|
| 101 | Ananya | 33.33% | APPROVED | All eligibility rules passed |
| 102 | Bharath | 31.25% | APPROVED | All eligibility rules passed |
| 103 | Charan | 22.22% | REJECTED | Age below 21 |
| 104 | Divya | 34.00% | APPROVED | All eligibility rules passed |
| 105 | Eshan | 21.43% | REJECTED | Credit score below 650 |
| 106 | Farah | N/A | INVALID | Monthly income is zero |
| 107 | Gokul | N/A | INVALID | Negative age |
| 108 | Harini | N/A | INVALID | Credit score exceeds 900 |
| 109 | Irfan | 42.50% | REJECTED | EMI ratio exceeds 40% and existing loans exceed 2 |
| 110 | Janani | 20.00% | REJECTED | Unsupported employment type |

### 5. Test Case Explanations

**TC01 – Ananya (APPROVED)**

- Age is 30, within the eligible age range.
- EMI ratio is 33.33%, within the permitted limit.
- Credit score is 780 (Excellent).
- Employment type is Salaried.
- Existing loans = 1.
- Expected result: APPROVED.

**TC02 – Bharath (APPROVED)**

- Age is 45, within the eligible age range.
- EMI ratio is 31.25%.
- Credit score is 720 (Good).
- Employment type is Salaried.
- Existing loans = 2, within the permitted limit.
- Expected result: APPROVED.

**TC03 – Charan (REJECTED)**

- Age is 19, below the minimum requirement of 21.
- Other eligibility parameters pass.
- Expected result: REJECTED due to age.

**TC04 – Divya (APPROVED)**

- Age is 38.
- EMI ratio is 34%.
- Credit score is 680 (Fair).
- Employment type is Self-employed.
- Monthly income is ₹50,000, above the minimum requirement.
- Existing loans = 1.
- Expected result: APPROVED.

**TC05 – Eshan (REJECTED)**

- Age is 52.
- EMI ratio is 21.43%.
- Credit score is 620, below the minimum qualifying score of 650.
- Expected result: REJECTED due to credit score.

**TC06 – Farah (INVALID)**

- Monthly income is zero.
- EMI ratio cannot be calculated because division by zero is not allowed.
- Expected result: INVALID – Zero income.

**TC07 – Gokul (INVALID)**

- Age is -5, which is invalid.
- Expected result: INVALID – Negative age.

**TC08 – Harini (INVALID)**

- Credit score is 950.
- Valid credit score range is 300–900.
- Expected result: INVALID – Credit score out of range.

**TC09 – Irfan (REJECTED)**

- Age is 41.
- Total EMI = ₹12,000 + ₹5,000 = ₹17,000.
- EMI ratio = 42.50%, exceeding the permitted 40%.
- Existing loans = 3, exceeding the maximum limit of 2.
- Expected result: REJECTED.

**TC10 – Janani (REJECTED)**

- Age is 33.
- EMI ratio is 20%.
- Credit score is 730 (Good).
- Employment type is Student, which is not supported.
- Expected result: REJECTED due to employment type.

### 6. Test Summary

| Test Result | Number of Applicants |
|---|---:|
| APPROVED | 3 |
| REJECTED | 4 |
| INVALID | 3 |
| **Total** | **10** |

### 7. Conclusion

The Loan Eligibility Engine was tested using ten different applicant records.

The test cases cover normal approval scenarios, rejection scenarios and invalid input scenarios.

The application successfully demonstrates age validation, income-to-EMI ratio calculation, credit score classification, employment validation, existing loan limits and final loan eligibility decisions.

Edge cases such as zero income, negative age and out-of-range credit scores are also included.

The test results demonstrate the use of Python 3.13 control statements, match/case, loops, type hints and f-strings in implementing a practical loan eligibility application.

**End of Test Document**