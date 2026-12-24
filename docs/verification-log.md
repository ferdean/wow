# Verification log

One line per ride check run, demonstration step and inspection (test plan, section 4). `tools/trace.py` reads the Item and Result columns: Item is an `RR-`, `D-` or `I-` ID, Result is `pass` or `fail`; the latest line of an item counts.

| Date | App version | Ride | Item | Result | Evidence | Note |
|------|-------------|------|------|--------|----------|------|
| 2026-11-12 | 0.2.0 | 2026-11-12T162426Z | RR-01 | pass | `check_ride.py` | 1 connection began 00, 07, then targets |
| 2026-11-12 | 0.2.0 | 2026-11-12T162426Z | RR-02 | pass | `check_ride.py` | 7 commands written, worst 0.8 ms; 0 replaced before writing; 1 equal to the one before |
| 2026-11-12 | 0.2.0 | 2026-11-12T162426Z | RR-03 | pass | `check_ride.py` | 6 steps, worst +1.0 ms |
| 2026-11-12 | 0.2.0 | 2026-11-12T162426Z | RR-04 | pass | `check_ride.py` | 5 target changes, worst +1.0 ms from one lead time (1.5 s) before the boundary; 0 boundaries without a change |
| 2026-11-13 | 0.2.0 | - | T-SYS-01 | pass | `pytest -m "pi and slow" tests/system`, 60 min | RR-02 pass: 121 commands written, worst 2.8 ms; loop lag worst 40.4 ms |
| 2026-11-13 | 0.3.0 | — | S-FIT-01 | pass | `pytest -m "pi and slow" tests/adapters/test_fit.py` | 14400 records encoded in 0.5 s on the Pi |
| 2026-11-13 | 0.3.0 | — | T-REC-03 | pass | `pytest -m "pi and slow" tests/system/test_kill.py` | 20 kills in 387 s; every sample older than 5 s on disk |
| 2026-11-13 | 0.3.0 | 2026-11-13T170154Z | RR-01 | fail | `check_ride.py` | `00 07 00`: an earlier run's writes with the same generation mixed in (SF-12); to run again with the fixed check |
| 2026-11-13 | 0.3.0 | 2026-11-13T170154Z | RR-02 | pass | `check_ride.py` | 61 commands written, worst 0.9 ms; 461 replaced before writing, 382 equal to the one before (ramp updates every second) |
| 2026-11-13 | 0.3.0 | 2026-11-13T170154Z | RR-03 | pass | `check_ride.py` | 5 steps, worst +1.0 ms |
| 2026-11-13 | 0.3.0 | 2026-11-13T170154Z | RR-04 | pass | `check_ride.py` | 4 target changes, worst +0.9 ms from one lead time (1.5 s, Ferran's `settings.json`) before the boundary |
| 2026-11-13 | 0.3.0 | 2026-11-13T170154Z | RR-05 | pass | `check_ride.py` | 6313 samples, none without power or heart rate |
| 2026-11-13 | 0.3.0 | 2026-11-13T170154Z | RR-12 | pass | `check_ride.py` | files written 0.29 s after finished |
| 2026-11-13 | 0.3.0 | 2026-11-13T170154Z | RR-13 | pass | `check_ride.py` | 0.3.0 in meta.json, journal, FIT |
| 2026-11-13 | 0.3.0 | 2026-11-13T170154Z | RR-14 | pass | `check_ride.py` | 6313 records, 6 laps, 0 pauses |
| 2026-11-13 | 0.3.0 | 2026-11-13T170154Z | D-13 | pass | screenshot 19:47, journal | trainer to its lowest level (`04 00`) at the end; Summary with every metric and the upload state 0.3 s after Finish |
| 2026-11-14 | 0.3.0 | 2026-11-13T170154Z | RR-01 | pass | `check_ride.py` after IM-66 | 1 connection began 00, 07, then targets |
| 2026-12-24 | 0.8.0 | — | D-30 | pass | gallery on the iPhone | battery low on Pre-ride and ride screen, then ? |
| 2026-12-24 | 0.8.0 | — | D-31 | pass | gallery on the iPhone | all six states readable, in 3C's words |
| 2026-12-24 | 0.8.2 | — | D-25 | pass | intervals.icu | uploaded by itself; power, heart rate and laps there; load correct (A-19); target power shown: yes (A-28) |
| 2026-12-24 | 0.8.0 | — | I-04 | pass | iPhone screenshots, 19:22 and 19:23 | digits: power 81.0, target 49.7, heart rate 49.3, step left 49.3 pt |
| 2026-12-24 | 0.8.0 | — | I-03 | pass | gallery on the iPhone; sizes measured in the built display | ERG controls at least 62 × 62 pt, resistance ± 181 × 120 pt; every control tapped with a thumb, none missed |
| 2026-12-24 | 0.8.0 | — | I-14 | pass | gallery on the iPhone | every Home state against 3C revision 3 |
| 2026-12-24 | 0.8.0 | — | I-15 | pass | gallery on the iPhone | every Pre-ride state against 3C revision 3 |
| 2026-12-24 | 0.8.0 | — | I-16 | pass | gallery on the iPhone | ERG ride screen states against 3C revision 3 |
| 2026-12-24 | 0.8.0 | — | I-17 | pass | gallery on the iPhone | resistance, workout done and free ride against 3C revision 3 |
| 2026-12-24 | 0.8.0 | — | I-20 | pass | gallery on the iPhone | Summary, past rides, calibration and Settings states against 3C revision 3 |
| 2026-12-24 | 0.8.0 | — | S-PW-01 | pass | `npm run test:e2e`, WebKit, iPhone 17 profile | 1 passed; ride screen back within 5 s of a reload mid-ride; viewport 402 × 681 |
| 2026-12-24 | 0.8.2 | — | D-35 | pass | Ferran's report | seen on the Pi before this date: signed in, sign-in accepted; the token file's mode is due with I-08 |
| 2026-12-24 | 0.8.2 | — | D-38 | pass | Ferran's report | seen on the Pi before this date: uploaded by itself, one activity in Garmin Connect and one in intervals.icu; the intervals.icu upload was off, so Garmin passed it on (A-74 confirmed) |
| 2026-12-24 | 0.8.2 | — | D-44 | pass | Ferran's report | seen on the Pi before this date: the page asks who is riding and Home names the rider |
| 2026-12-24 | 0.8.2 | — | D-45 | pass | Ferran's report | seen on the Pi before this date: each rider's own settings after a switch |
| 2026-12-24 | 0.8.2 | — | I-01 | pass | code at `7791e98`, read by Claude | the one write goes to the control point 0x2AD9, with op codes 00, 04, 05, 07 and 13; reads and subscriptions are those of ICD 4.1.2; no ANT+, Zwift or Cycling Power |
| 2026-12-24 | 0.8.2 | — | I-09 | pass | code at `7791e98`, read by Claude; 69 gallery states opened in Chrome | HTTP clients only in `intervals_icu` and `garmin_connect`; the display requested nothing but its own server; the built files name svelte.dev and w3.org only as error texts and a namespace |
| 2026-12-24 | 0.8.2 | — | I-10 | pass | gate through SL-15 at `7791e98` | 116 requirements verified by T, each with a test that needs no trainer or strap; those of APP-802, APP-808 and APP-811 run on the Pi with simulated devices; `SimConnector` implements `GattConnector` (strict mypy) |
| 2026-12-24 | 0.8.2 | — | I-11 | pass | `testdata/`, read by Claude | JSON and JSON Lines, apart from the TLS test certificates; 30 timeline pairs complete; README corrected (SF-56) |
| 2026-12-24 | 0.8.2 | — | I-13 | pass | gate through SL-15 at `7791e98` | flake8, strict mypy, svelte-check, ESLint and tsc: zero findings; 704 pytest and 131 Vitest tests passed |
| 2026-12-24 | 0.8.2 | — | D-33 | pass | intervals.icu and Garmin Connect, checked by Ferran | a virtual ride with its map, speed, distance and elevation in both, distance and climb on the Summary (A-69 confirmed); average speed realistic next to an outdoor ride of similar power (A-67 confirmed); no route in the Past rides list is fine (SF-48) |
| 2026-12-24 | 0.8.2 | — | D-41 | pass | Garmin Connect, checked by Ferran | seen on an upload instead of `wow-garmin check`: a ride reached Garmin Connect at least four weeks after the login, with no new login (A-75 confirmed) |
