# Day 3: Validation Layer

## Goal
Scan the messy telemetry and record every broken record in an issues table (report only; fixing is Day 4).

## Key concepts
- **Read raw data as text** (`dtype=str, keep_default_na=False`) so nothing is silently converted.
- **Validation vs alerting:** validation asks "is this record broken?"; alerting asks "is the satellite in trouble?"
- **Severity:** error = field can't be trusted; warning = usable but needs attention.

## Checks
| Check | Catches | Severity |
|-------|---------|----------|
| missing_value | Blank required fields | error |
| invalid_type / out_of_range | Text in number fields, impossible values | error |
| duplicate_record | Records that arrived twice | warning |
| late_arrival | Received more than 5 minutes after measurement | warning |

## Results
170 rows checked, 23 issues: 3 invalid_type (rows 160, 163, 166), 5 duplicates, 15 late arrivals.

## Check-yourself answers
1. **Low battery isn't an issue:** 21.96 V is a valid, in-range reading; it's bad news, so it's an alert (Day 8).
   **Silent satellite isn't an issue:** validation checks rows that exist; detecting missing rows needs an expected schedule (Day 8).
2. **15 late arrivals:** minutes 30–34 = 5 timestamps × 3 satellites.
3. **Without `keep_default_na=False`:** pandas turned the text `N/A` into NaN, which destroys evidence of what actually arrived.
   Lesson: in the raw layer, never let a tool change data before you've seen it.