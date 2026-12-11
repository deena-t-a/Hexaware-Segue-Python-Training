# Set 3 – Course Waitlist

# Invoice Due-Date and Time-Zone Calculator

A Python utility for calculating invoice due dates, overdue day counts, working-day rollovers across holidays, and overdue invoice rankings across multiple time zones.

## Topics Covered
* **Date & Time Arithmetic:** Computing 30-day due timestamps (`datetime` + `timedelta`) and full overdue days.
* **Time-Zone Conversions (`zoneinfo`):** Converting aware timestamps across `UTC`, `Asia/Kolkata`, and `America/New_York`, and distinguishing naive vs. aware `datetime` objects.
* **Working-Day Calculation:** Advancing to the next business day while skipping weekends and supplied holiday dates.
* **Safe Lookup & Guard Clauses:** Returning `Invoice | None` using early guard clauses instead of nested `if` blocks.
* **Custom Sorting:** Ordering overdue invoices with `sorted()` and a `lambda` key by overdue days and invoice amount.

## File Guide
* `invoice_due_calculator.py` — Data model, time-zone conversion, due-date and overdue logic, working-day helper, `None`-safe lookup, sorted overdue report, and boundary case runner.

## Running
Requires Python 3.10+ (uses the Python standard library only).

```bash
python3 invoice_due_calculator.py