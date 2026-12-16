# Day 4: Cleaning into a Processed Layer

## Goal
Turn the messy raw data into a trusted processed dataset.

## Key concepts
- **Raw vs processed:** raw is never edited (it's the evidence); cleaning writes a new file.
- **Repair, don't delete:** fix at the smallest level possible (field rather than row, row rather than file).
- **Reconciliation:** rows in − rows removed = rows out, so no data is lost silently.
- **Idempotency:** running twice gives the same result, so scheduler retries are safe.

## Cleaning steps
1. Remove exact duplicates (keep the first copy)
2. Standardize text (trim spaces, consistent capitals)
3. Convert numbers; blank values that are invalid or out of range
4. Convert timestamps to UTC datetimes
5. Add derived columns: `latency_seconds`, `is_late`

## Results
170 rows in → 5 duplicates removed → 165 rows out. Reconciliation: True.
3 bad temperatures nulled; 15 late records flagged (kept, not removed).
`temperature_c` went from object (text) back to float64.

## Check-yourself answers
1. **Blank the field, not the row:** row 160 had one bad value and five good ones; deleting it would lose good data.
2. **Only duplicates in reconciliation:** duplicates are redundant copies and are the only rows removed.
   Bad temperatures and late records are real, unique readings and stay in the data.
3. **Idempotent:** two runs gave identical output, so an Airflow retry won't double the data.