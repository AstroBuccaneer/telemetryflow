# Day 2: Injecting Realistic Data Quality Issues

## Goal
Take the clean Day 1 telemetry and deliberately add the problems a real pipeline must catch.

## Why do this on purpose?
Real telemetry is messy: packets drop, sensors glitch, ground stations resend records.
Planting known problems lets me prove later that the pipeline catches every one of them.

## The five scenarios
| # | Problem | How it's simulated |
|---|---------|--------------------|
| 1 | Duplicate records | 5 random rows copied |
| 2 | Temperature arrives as text | 3 values replaced with `ERR`, `N/A`, `sensor_fault` |
| 3 | Battery failing | SAT-002 loses 0.3 V per minute after minute 40 |
| 4 | Satellite goes silent | SAT-003 readings removed after minute 45 |
| 5 | Late batch | `received_at` column added; minutes 30–35 arrive 20 minutes late |

## Key concepts
- **One function per scenario:** small functions are easier to test and reuse.
- **Masks:** True/False filters that select only the rows to change.
- **Separate random generator (`random.Random(99)`):** keeps the Day 1 data unchanged while the mess is also reproducible.
- **Order matters:** temperatures are corrupted near the end because a text column can't be used for math.

## Results
- 170 rows total (Day 1 had 180)
- 5 duplicates, 3 bad temperatures
- Lowest battery: SAT-002 at 21.96 V

## Check-yourself answers
1. **Row count:** `silence_satellite` removed 15 rows (SAT-003, minutes 45–59), and `add_duplicates` added 5.
   180 − 15 + 5 = 170. Per satellite: SAT-001 = 60 + 1, SAT-002 = 60 + 2, SAT-003 = 60 − 15 + 2.
2. **Why `.astype(object)`:** without it, pandas warns about putting text in a `float64` column,
   and newer pandas versions raise an error. Lesson: one bad value changes the type of the whole column.
3. **Why about 22 V:** the drain runs from minute 40 to minute 59 = 19 minutes × 0.3 V = 5.7 V lost.
   28 − 5.7 ≈ 22.3 V; the actual 21.96 V reflects normal sensor noise.