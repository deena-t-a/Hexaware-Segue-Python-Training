# Test Strategy Note — Discount & Checkout Engine

## 1. Automated vs. Manual Testing

- **Automated Testing (Unit, Integration & Contract Suites)**:
  - **What to automate**: Deterministic pricing math, coupon + loyalty stacking rules, discount rate/amount caps, boundary conditions, invalid input/exception handling, and regression tests for previously reported defects.
  - **Why**: Executes rapidly in CI on every commit/PR, prevents regressions at low cost, and enforces exact numeric invariants without human error.
- **Manual Testing (Exploratory, UX & Edge-Case Verification)**:
  - **What to keep manual**: End-to-end checkout flow usability, visual clarity of discount breakdowns on cart/receipt UIs, customer-support escalation scenarios, and ad-hoc exploratory probing of unfamiliar coupon/promo combinations.
  - **Why**: Human testers catch presentation issues, ambiguous copy, and unexpected user journeys that scripted assertions alone do not evaluate.

## 2. Where Performance Testing Fits

- **Promotional & Peak Traffic Events**: Run load, stress, and soak tests ahead of flash sales, holiday campaigns, or loyalty tier launches when concurrent requests hit `calculate_total` and downstream order/payment services.
- **Latency & Throughput Budgets**: Validate p95/p99 response times and CPU/memory behavior under sustained concurrency so discount rule evaluation never becomes a checkout bottleneck.
- **Staging / Production-Like Environments**: Execute performance benchmarks in isolated, production-scaled environments with realistic traffic profiles rather than on developer laptops or inside unit test runs.
