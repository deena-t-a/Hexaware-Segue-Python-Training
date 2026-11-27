# Set 2 – Utility Billing Calculator

A Python 3.13 command-line utility billing application for an electricity distribution company. It computes progressive slab-based energy charges, applies category-specific fixed charges, adjusts bills for late-payment surcharges and online-payment rebates, validates meter readings interactively, and produces a formatted 12-month consumption statement.

## Prerequisites & Setup

* **Python Version:** Python 3.13 (uses standard library only; no external `pip` dependencies required)
* **Verify Python version:**
  ```bash
  python --version
  ```

## Folder Contents

```text
Set_2_Utility_Billing_Calculator/
├── utility_billing_calculator.py   # Core billing engine, interactive loop & 12-month statement
├── boundary_test_values.py         # Automated verification for slab boundaries (100, 101, 200, 201, 400, 401)
├── sample_runs.txt                 # Recorded CLI sample session and 12-month statement output
└── README.md                       # Documentation, tariff rules, and execution instructions
```

## How to Run

1. Navigate into the project directory:
   ```bash
   cd Set_2_Utility_Billing_Calculator
   ```

2. Run the interactive billing calculator:
   ```bash
   python utility_billing_calculator.py
   ```
   * Enter the consumer category (`domestic`, `commercial`, or `industrial`).
   * Indicate whether late-payment surcharge (`y/n`) or online-payment rebate (`y/n`) applies.
   * Enter monthly unit readings one by one (invalid inputs such as negative values or text are rejected safely).
   * Enter `q` to finish reading entry and generate the 12-month consumption statement.

3. Run the boundary value verification script:
   ```bash
   python boundary_test_values.py
   ```

## Tariff & Billing Rules

### 1. Progressive Energy Slabs (`if-elif` logic)
| Consumption Slab | Rate per Unit |
| :--- | ---: |
| `0 – 100` units | 3.00 |
| `101 – 200` units | 4.50 |
| `201 – 400` units | 6.00 |
| Above `400` units | 7.50 |

### 2. Fixed Charges by Consumer Category (`match/case`)
| Consumer Category | Monthly Fixed Charge |
| :--- | ---: |
| `domestic` | 50.00 |
| `commercial` | 150.00 |
| `industrial` | 300.00 |

### 3. Surcharge, Rebate & Operator Precedence
* **Late-Payment Surcharge:** `+5%` of subtotal (`energy_charge + fixed_charge`)
* **Online-Payment Rebate:** `-3%` of subtotal (`energy_charge + fixed_charge`)
* **Precedence Expression:**
  ```python
  net_payable = subtotal + subtotal * surcharge_rate - subtotal * rebate_rate
  ```
  Because `*` has higher operator precedence than `+` and `-` in Python, `subtotal * surcharge_rate` and `subtotal * rebate_rate` evaluate first before addition and subtraction proceed left-to-right.

## Boundary Test Values (Domestic, No Surcharge/Rebate)

| Units | Boundary Description | Energy Charge | Fixed Charge | Subtotal | Net Payable |
| :---: | :--- | ---: | ---: | ---: | ---: |
| `100` | Upper bound of Slab 1 | 300.00 | 50.00 | 350.00 | 350.00 |
| `101` | Lower bound of Slab 2 | 304.50 | 50.00 | 354.50 | 354.50 |
| `200` | Upper bound of Slab 2 | 750.00 | 50.00 | 800.00 | 800.00 |
| `201` | Lower bound of Slab 3 | 756.00 | 50.00 | 806.00 | 806.00 |
| `400` | Upper bound of Slab 3 | 1950.00 | 50.00 | 2000.00 | 2000.00 |
| `401` | Lower bound of Slab 4 | 1957.50 | 50.00 | 2007.50 | 2007.50 |