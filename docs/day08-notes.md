# Day 8: Operational Alerts

## Goal
Detect when a satellite is in trouble and store alerts in the database, tied to each run.

## Key concepts
- **Validation vs alerting:** validation asks "is the data broken?"; alerts ask "is the satellite in trouble?" Alerts run on cleaned data.
- **Thresholds and escalation:** battery warning below 25 V, critical below 23 V.
- **Alert fatigue:** readings are grouped into one alert per satellite per problem.
- **Detecting absence:** a silent satellite has no rows, so compare its last reading to the fleet's newest reading.

## Alert rules
| Alert | Condition | Severity |
|-------|-----------|----------|
| LOW_BATTERY | battery < 25 V | warning; critical if < 23 V |
| HIGH / LOW_TEMPERATURE | temp > 45 °C or < −10 °C | critical |
| WEAK_SIGNAL | signal < −105 dBm | warning |
| LATE_DATA | arrived > 5 min after measurement | warning |
| SATELLITE_SILENT | > 5 min behind the fleet | critical |

## Results
5 alerts: SAT-002 LOW_BATTERY (critical, 21.96 V), SAT-003 SATELLITE_SILENT (critical, 15 min), 3 × LATE_DATA (warning).
Every Day 2 scenario is now caught: duplicates and bad values by validation; battery, silence, and late batch by alerts.

## Check-yourself answers
1. **One alert for 10 readings:** grouping by satellite prevents alert fatigue; one alert carries the count, time range, and worst value.
2. **No temperature alerts isn't a bug:** the data peaks around 26.6 °C. Lowering the threshold to 25 °C fired 3 alerts, proving the rule works.
3. **Fleet time, not the clock:** the simulated data is from Jan 1, 2026 UTC; using today's date would flag every satellite as silent.
   Live systems would use the current clock.