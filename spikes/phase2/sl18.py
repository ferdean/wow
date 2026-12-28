"""Pure helpers for the SL-18 spikes V-1 to V-3. Throwaway: not app code."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from statistics import fmean

G = 9.81
AIR_DENSITY = 1.2
TRAINER_MIN_W = 50


@dataclass(frozen=True)
class Rider:
    """Rider and bike, with the drag of riding on the hoods."""

    mass_kg: float = 90.0
    cda_m2: float = 0.32
    crr: float = 0.004


@dataclass(frozen=True)
class Phase:
    """One hold of a spike: a label, what the trainer gets, how long."""

    label: str
    seconds: float
    grade_pct: float | None = None
    watts: int | None = None
    gear: float | None = None


@dataclass(frozen=True)
class Row:
    """One second of a spike: the phase, what the trainer reported."""

    t: float
    phase: str
    power_w: float | None
    speed_kmh: float | None
    target_w: int | None = None


@dataclass(frozen=True)
class Summary:
    """The settled means of one phase."""

    phase: str
    power_w: float | None
    speed_kmh: float | None
    target_w: float | None
    tracking_w: float | None
    seconds: int


def numbers(text: str) -> list[float]:
    return [float(part) for part in text.split(",") if part.strip()]


def climb_power(speed_kmh: float, grade_pct: float, rider: Rider) -> float:
    """Return the power to hold a speed on a grade; negative downhill."""
    v = speed_kmh / 3.6
    theta = math.atan(grade_pct / 100)
    gravity = rider.mass_kg * G * (math.sin(theta)
                                   + rider.crr * math.cos(theta))
    drag = 0.5 * AIR_DENSITY * rider.cda_m2 * v * v
    return (gravity + drag) * v


def virtual_target(trainer_kmh: float, gear: float, grade_pct: float,
                   rider: Rider, high_w: int) -> int:
    """Return the ERG target of a virtual gear on a grade.

    The virtual speed is the trainer's speed times the gear: a gear below
    1 is easier than the physical one. The target is kept inside what the
    trainer can hold and what the rider allowed.
    """
    watts = climb_power(trainer_kmh * gear, grade_pct, rider)
    return int(min(high_w, max(TRAINER_MIN_W, round(watts))))


def slope_phases(grades: Sequence[float], hold: float) -> list[Phase]:
    return [Phase(f"{g:g} %", hold, grade_pct=g) for g in grades]


def virtual_phases(gears: Sequence[float], grade: float,
                   hold: float) -> list[Phase]:
    return [Phase(f"gear {k:g} on {grade:g} %", hold, grade_pct=grade,
                  gear=k) for k in gears]


def speed_phases(watts: Sequence[float], grades: Sequence[float],
                 hold: float) -> list[Phase]:
    erg = [Phase(f"ERG {w:g} W", hold, watts=int(w)) for w in watts]
    sim = [Phase(f"slope {g:g} %", hold, grade_pct=g) for g in grades]
    return erg + sim


def _mean(values: Sequence[float | None]) -> float | None:
    present = [v for v in values if v is not None]
    return fmean(present) if present else None


def summarise(rows: Sequence[Row], phases: Sequence[Phase],
              settle: float) -> list[Summary]:
    """Return each phase's means after its first settle seconds."""
    out = []
    for phase in phases:
        mine = [r for r in rows if r.phase == phase.label]
        if not mine:
            out.append(Summary(phase.label, None, None, None, None, 0))
            continue
        start = mine[0].t
        kept = [r for r in mine if r.t - start >= settle]
        errors = [abs(r.power_w - r.target_w) for r in kept
                  if r.power_w is not None and r.target_w is not None]
        out.append(Summary(
            phase.label, _mean([r.power_w for r in kept]),
            _mean([r.speed_kmh for r in kept]),
            _mean([r.target_w for r in kept]),
            fmean(errors) if errors else None, len(kept)))
    return out


def table(summaries: Sequence[Summary]) -> list[str]:
    def cell(value: float | None, spec: str) -> str:
        return "--" if value is None else format(value, spec)

    lines = [f"{'phase':<20} {'power W':>8} {'speed km/h':>10} "
             f"{'target W':>8} {'|P-T| W':>8} {'s':>4}"]
    for s in summaries:
        lines.append(f"{s.phase:<20} {cell(s.power_w, '.0f'):>8} "
                     f"{cell(s.speed_kmh, '.1f'):>10} "
                     f"{cell(s.target_w, '.0f'):>8} "
                     f"{cell(s.tracking_w, '.0f'):>8} {s.seconds:>4}")
    return lines
