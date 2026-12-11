# Payment Settlement Error & Ingestion Summary Report

- Total rows processed: 200
- Valid rows ingested: 185
- Failed rows quarantined: 15

## Failures per Error Type (Counter)
- `InvalidAmountError`: 10
- `KeyError`: 5

## Total Valid Amount per Payment Mode
- `CARD`: 383969.02 (rows: 39)
- `IMPS`: 351340.10 (rows: 27)
- `NEFT`: 540429.05 (rows: 47)
- `NETBANKING`: 461714.89 (rows: 33)
- `UPI`: 507827.74 (rows: 39)

## Failed Row Details
- Row 13 (`TXN-0012`) [KeyError]: Row 13: missing or empty required column 'payment_mode'
- Row 26 (`TXN-0025`) [InvalidAmountError]: Row 26 (TXN-0025): non-numeric amount 'N/A'
- Row 34 (`TXN-0033`) [InvalidAmountError]: Row 34 (TXN-0033): amount must be positive, got -250.0
- Row 48 (`TXN-0047`) [KeyError]: Row 48: missing or empty required column 'payment_mode'
- Row 64 (`TXN-0063`) [InvalidAmountError]: Row 64 (TXN-0063): non-numeric amount 'N/A'
- Row 75 (`TXN-0074`) [InvalidAmountError]: Row 75 (TXN-0074): amount must be positive, got 0.0
- Row 89 (`TXN-0088`) [KeyError]: Row 89: missing or empty required column 'payment_mode'
- Row 106 (`TXN-0105`) [InvalidAmountError]: Row 106 (TXN-0105): non-numeric amount 'N/A'
- Row 119 (`TXN-0118`) [InvalidAmountError]: Row 119 (TXN-0118): amount must be positive, got 0.0
- Row 135 (`TXN-0134`) [KeyError]: Row 135: missing or empty required column 'payment_mode'
- Row 153 (`TXN-0152`) [InvalidAmountError]: Row 153 (TXN-0152): non-numeric amount 'N/A'
- Row 161 (`TXN-0160`) [InvalidAmountError]: Row 161 (TXN-0160): amount must be positive, got 0.0
- Row 180 (`TXN-0179`) [KeyError]: Row 180: missing or empty required column 'payment_mode'
- Row 192 (`TXN-0191`) [InvalidAmountError]: Row 192 (TXN-0191): non-numeric amount 'N/A'
- Row 197 (`TXN-0196`) [InvalidAmountError]: Row 197 (TXN-0196): amount must be positive, got 0.0
