# Day 1: Project Setup and Synthetic Telemetry Generator

## Goal
Set up the project and generate fake satellite telemetry saved as a CSV.

## Setup
- Created a virtual environment (`python3 -m venv .venv`) to keep project packages isolated.
- Initialized Git, connected the repo to GitHub, and authenticated with a personal access token
  (GitHub no longer accepts passwords for `git push`).
- `.gitignore` excludes `.venv/`, `data/`, and `__pycache__/` so only source code is pushed.

## How the generator works
- Outer loop walks through time (one timestamp per interval).
- Inner loop creates one reading per satellite at each timestamp.
- Row count = timestamps × satellites.
  - 60 minutes at 60-second intervals = 60 timestamps × 3 satellites = 180 rows
  - 10 minutes = 10 × 3 = 30 rows

## Realistic sensor values
- `random.gauss(mean, std_dev)` draws from a normal distribution (bell curve).
- Example: `gauss(28.0, 0.5)` means battery voltage averages 28 V, and about 95% of readings
  fall between 27 V and 29 V.

## Reproducibility with seeds
- `random.seed(42)` makes the "random" data identical on every run and on any machine.
- Changing the seed changes the values, not the row count.
- Verified: seed 42 produced identical altitudes (549.94, 550.06, 549.63) on two different machines.
- Why it matters: bugs can be reproduced exactly.

## Experiments run
| Change    | Result                                     |
|-----------|--------------------------------------------|
| seed=7    | Different values, still 180 rows           |
| seed=42   | Matched the reference run exactly          |
| minutes=10| 30 rows; first rows identical to the 60-min run |