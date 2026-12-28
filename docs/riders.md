# Riders who share the trainer

Operating notes for several riders, in the app since 0.8.2. The phase documents have the rest: requirements APP-921 to APP-929, decision AD-24 (3A), the files and messages in the ICD (IF-06, IF-09, IF-10), tests T-RDR-01 to T-RDR-11.

## Why a release and not just the settings

Switching FTP, zones and weight in Settings before each ride works for the watts, but not for the rest:

- **Accounts:** the intervals.icu account would have to be typed in again on each switch (athlete ID and API key), and Garmin Connect needs `wow-garmin login` over SSH with an MFA code. Left as they are, her rides land in your intervals.icu and Garmin Connect, in your training load.
- **Retries:** the upload worker sends every waiting ride through the account set *now*, so a ride of yours still retrying when she switches goes to her account.
- **Forgetting:** nothing on screen shows whose settings are in force, so a forgotten switch rides your workout at her FTP.

## What it does

With a `[riders]` table in `wow.toml`, each rider has their own settings, intervals.icu account, Garmin Connect sign-in and workout list. The page asks **"Who's riding?"** on its start screen, and Home shows the rider and their FTP with **Switch rider**. Every new ride records its rider in `meta.json`, and both upload workers send a ride through **its own rider's** account, whoever is chosen later. Past rides lists the rider's own rides. Without the table nothing changes: one rider, the files where they were.

```mermaid
flowchart LR
    S["Start screen<br/>Who's riding?"] -->|rider_choose| R["Riders<br/>rider.json"]
    R --> P["Settings panel<br/>riders/&lt;id&gt;/settings.json"]
    R --> C["Workout catalog<br/>their intervals.icu, their cache"]
    R --> D["Device manager<br/>their strap"]
    P -->|Start| M["meta.json<br/>rider: &lt;id&gt;"]
    M --> U["Upload workers"]
    U -->|"the ride's rider"| I[(their intervals.icu)]
    U -->|"the ride's rider"| G[(their Garmin Connect)]
```

| Kept per rider | Shared |
|---|---|
| FTP, zones, weight, lead time, strap warning, free-ride level, last route, both upload switches | The trainer (a new rider starts with the first rider's trainer and lead time) |
| intervals.icu account and its workout cache | Calibration |
| Garmin Connect tokens | Routes folder, the Pi, the certificate |
| Heart-rate strap (none until chosen) | Past rides on disk (each list shows its rider's) |

Rules:

- The rider changes only outside a ride and Calibration (`invalid_state` otherwise); a change from Pre-ride, the Summary, Past rides or Settings goes to Home.
- The start screen sends a choice only when it differs from the rider riding now, so a page reload doesn't move anyone off Pre-ride.
- The rider riding now survives a restart (`rider.json`).
- A ride without a `rider` field (every ride before 0.8.2) is the first rider's. A ride of a rider removed from `wow.toml` waits for that rider's accounts and shows in no list.
- An interrupted ride is taken up by its own rider: Continue or Finish switches to them first.
- A download of the rider before is stopped and its answer dropped, so her calendar never lands in your cache.

## Files

```
/var/lib/wow/
├── rider.json                 the rider riding now
├── riders/
│   ├── ferran/                first rider: a copy of the files below, made once
│   │   ├── settings.json
│   │   ├── secrets.json       0600
│   │   ├── garmin/            0700, tokens of wow-garmin --rider ferran login
│   │   └── cache/intervals.json
│   └── janneke/                  created empty; filled from her Settings
├── rides/<id>/meta.json       "rider": "janneke"
├── settings.json, secrets.json, garmin/, cache/   left as they were, no longer read
```

The first start with the table copies `settings.json`, `secrets.json`, `garmin/` and `cache/intervals.json` into the first rider's directory, aside and renamed into place. The originals stay, so going back to one rider still works (their settings then miss whatever changed since). `deploy/install.sh` keeps `riders/*/secrets.json` at 0600 and `riders/*/garmin` at 0700, owned by `wow`.

## Set up on the Pi

1. Install 0.8.2 as usual (laptop: gate and display build; Pi: `git pull`, `uv sync --frozen`, copy the display, `sudo deploy/install.sh`).
2. Add the riders to `/etc/wow/wow.toml`, **you first** (your files become yours), IDs in lower case:
   ```toml
   [riders]
   ferran = "Ferran"
   janneke = "Janneke"
   ```
   `deploy/wow.pi.toml` has the same lines commented out.
3. `sudo systemctl restart wow`, then `journalctl -u wow -b | grep -E "copy|started"`: one line saying `riders/ferran` gets a copy, then `wow 0.8.2 started`.
4. Her phone needs the Pi's root certificate once, as yours did (`http://wow.local`, then trust it in iOS Settings).
5. On the page: tap her name, **Settings for …**: her FTP, zones, weight, her strap if she has one, her intervals.icu account (typed on the phone, never into a chat).
6. Her Garmin Connect, if she wants it: `sudo -u wow /opt/wow/venv/bin/wow-garmin --rider janneke login`, then `… --rider janneke check`. Yours is already in place (copied), and from now on every `wow-garmin` call names the rider.

Back to one rider: delete the `[riders]` table and restart. The app then reads the top-level files again, which don't have the changes made since; copy `riders/ferran/*` back over them first if you want those.

## Assumptions

In the register of Phase 5, section 53.5: R-A1 is A-77, R-A2 is A-78. R-A3 is seen in D-44.

| ID | Assumption | Check |
|---|---|---|
| R-A1 | Her iPhone trusts the private root the same way yours does (Phase 2 S8) | R-8 |
| R-A2 | Two Garmin accounts' tokens can live side by side on the Pi: python-garminconnect keeps each in the directory it's given | R-4 |
| R-A3 | Two pages open at once (both phones) are fine: the hub already serves several pages, each sees the same state | R-2 |

## Checks on the Pi

Session DS-9 of the test plan (section 7); results go into `docs/verification-log.md` under the D number.

| Here until 24 Dec 2026 | Test plan | |
|---|---|---|
| R-1 | D-43 | Set up two riders |
| R-2 | D-44 | Who's riding, Home |
| R-3 | D-45 | Each rider's own settings |
| R-4 | D-46 | The second Garmin sign-in |
| R-5 | D-47 | The second rider's ride goes to her accounts |
| R-6 | D-48 | Past rides per rider |
| R-7 | D-49 | Reboot |
| R-8 | D-50 | Her phone, no certificate warning |
