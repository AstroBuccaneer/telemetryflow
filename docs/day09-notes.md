# Day 9: SQL Analytics

## Goal
Write the queries a mission operations team would ask the database.

## Queries and SQL skills
| Query | Question | Skill |
|-------|----------|-------|
| Q1 | Overall status per satellite | JOIN, GROUP BY, aggregates, FILTER |
| Q2 | Latest reading per satellite | DISTINCT ON |
| Q3 | Battery change between readings | Window function LAG, CTE |
| Q4 | Battery trend over time | date_bin time windows, pivot with FILTER |
| Q5 | Pipeline health | HAVING |

## Results
- Q1: 60 / 60 / 45 readings; SAT-002 lowest battery 21.96 V; missing temps: SAT-001 = 2, SAT-002 = 1
- Q2: SAT-003 last seen 00:44, the others 00:59
- Q4: SAT-002 averages 28.01, then 26.34, then 23.60 V; SAT-003 blank in the last window

## Check-yourself answers
1. **Noise vs signal:** noise (±0.5 V) is bigger than the drain (−0.3 V/min), so minute-to-minute changes look random.
   Averaging 10 readings cancels the noise and reveals the trend.
2. **NULL vs 0:** zeros would drag SAT-001's average from ~19.6 to ~18.9 °C, which is wrong but believable.
   NULL means unknown and is excluded from AVG.
3. **Blank SAT-003 cell:** no readings after 00:45, the same silence the Day 8 alert caught.
   **WHERE vs HAVING:** order is FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY.
   WHERE filters rows before grouping (no averages yet); HAVING filters groups after aggregation.