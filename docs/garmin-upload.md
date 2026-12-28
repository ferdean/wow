# Garmin Connect upload

Operating notes for the upload to Garmin Connect, in the app since 0.8.2. The phase documents have the rest: requirements APP-614 to APP-617, APP-710 and APP-831, decision AD-23 (3A), interface IF-14 (ICD), tests T-GAR-01 to T-GAR-15.

## What it does

When a ride finishes with **Upload rides to Garmin Connect** on (Settings, default off), wow uploads `ride.fit` to Garmin Connect. It works like the intervals.icu upload: the same worker and states (pending, uploading, done, retrying, failed, auth_error), a retry every 15 minutes for 7 days, the state in `meta.json` under its own keys (`garmin_upload`, `garmin_upload_first_utc`, `garmin_upload_last_utc`, `garmin_upload_attempts`), **Try again**/**Upload now** on the Summary, and the state in Past rides. Rides on simulated devices are never uploaded by themselves. wow only sends rides to Garmin; it reads nothing from there.

```mermaid
flowchart LR
    F[Finish] --> M["meta.json<br/>garmin_upload: pending"]
    M --> W["UploadWorker<br/>(target GARMIN)"]
    W --> A["adapters/garmin_connect<br/>tokens from garmin/"]
    A -->|python-garminconnect| G[(Garmin Connect)]
    G -.->|partner sync| I[(intervals.icu)]
    L["wow-garmin login<br/>(once, on the Pi)"] --> T["/var/lib/wow/garmin/<br/>garmin_tokens.json"]
    T --> A
```

## How it reaches Garmin

Garmin has no API for uploading activities: the Personal API key (Oct 2026) only reads, and the business Training and Courses APIs push workouts and routes, not rides. So wow uses [python-garminconnect](https://github.com/cyberjunky/python-garminconnect) 0.3.20, an unofficial client that signs in the way the Garmin Connect app does. That brings two risks: Garmin broke every such client in March 2026 and can do it again, and the account's refresh token sits on the Pi.

- **Sign-in:** `wow-garmin login` asks for the email, password and MFA code once and stores only the tokens (directory 0700, file 0600, written by the library). The service never sees the password.
- **Upload:** each upload loads the tokens and posts the file with `Garmin.upload_activity`; the library writes refreshed tokens back. Library retries are off (`retry_attempts=0`), so only the worker's 15-minute retry applies; an upload that takes longer than 60 s counts as a failed try.

| Garmin's answer | Outcome | State |
|---|---|---|
| 2xx, no failures in the import report | created | done |
| 409, or a failure saying "Duplicate" | known | done |
| 401 or 403 after the library's token refresh; tokens missing or unreadable | key refused | auth_error (waits for the rider) |
| 429, 5xx, no answer, network error, 60 s timeout | try again | retrying |
| other 4xx, invalid file | refused | failed |

## Assumptions

In the register of Phase 5, section 53.5: G-1 is A-73, G-2 is A-74, G-4 is A-75, G-5 is A-76. G-3 isn't followed up, because the app never uploads as an import.

| ID | Assumption | Source | Check |
|---|---|---|---|
| G-1 | Garmin answers a second upload of the same file with 409 | python-garminconnect's `import_activity` treats 409 as a duplicate | P-3 |
| G-2 | An uploaded ride reaches intervals.icu through the Garmin link, as the web import did (F-35) | Phase 2 F-35, for the web import only | P-2 |
| G-3 | `--import` uploads are not passed on to intervals.icu | python-garminconnect's docstring ("not re-exported to third parties like Strava"); intervals.icu not named | P-4 |
| G-4 | The stored tokens keep working for weeks without a new login | none: refresh-token lifetime not published | P-8 |
| G-5 | Garmin names the activity itself (the upload has no name, and its answer has no activity ID to rename) | python-garminconnect 0.3.20 source | P-2 |

## Install and sign in on the Pi

```
uv sync --frozen
sudo deploy/install.sh                       # display built on the laptop, as always
sudo -u wow /opt/wow/venv/bin/wow-garmin login
sudo -u wow /opt/wow/venv/bin/wow-garmin check
```

Run `wow-garmin` as `wow`, so the tokens belong to the service (`install.sh` also fixes their owner). On the laptop: `uv run wow-garmin --config wow.toml login`. From 0.8.2, with a `[riders]` table in `wow.toml`, every call names the rider (`--rider janneke login`) and the tokens go to `riders/<id>/garmin/` (`docs/riders.md`).

To stop using it: switch it off in Settings, then `wow-garmin logout`.

## Checks on the Pi

Session DS-9 of the test plan (section 7); results go into `docs/verification-log.md` under the D number.

| Here until 24 Dec 2026 | Test plan | |
|---|---|---|
| P-1 | D-35 | Sign in, check |
| P-2 | D-36 | Upload a past ride by hand |
| P-3 | D-37 | The same file again |
| P-4 | — | Dropped: an upload as an import |
| P-5 | D-38 | A ride uploads by itself |
| P-6 | D-39 | Wi-Fi off at Finish |
| P-7 | D-40 | Signed out, then in again |
| P-8 | D-41 | The sign-in after four weeks |
| P-9 | D-42 | Both uploads on |
