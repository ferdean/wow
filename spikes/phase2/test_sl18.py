import argparse
import asyncio
import json
from pathlib import Path
from typing import Any

import pytest

import ftms_codec as codec
import sl18
import spike_trainer as spike
from test_spikes import FakeChar, FakeTrainer, no_stale_link

RIDER = sl18.Rider()


def test_simulation_command_follows_table_4_20() -> None:
    sim = codec.Simulation(6.0, 0.0, 0.004, 0.51)
    assert codec.simulation_command(sim) == bytes.fromhex("11" "0000"
                                                          "5802" "28" "33")
    down = codec.simulation_command(codec.Simulation(-2.0))
    assert down[3:5] == bytes.fromhex("38ff")
    assert codec.decode_simulation(down[1:]) == codec.Simulation(-2.0)


def test_simulation_changed_status_is_described() -> None:
    text = codec.describe_status(bytes.fromhex("12" "0000" "2c01" "28" "33"))
    assert text == ("simulation parameters changed: grade 3.00 %, wind "
                    "0.000 m/s, crr 0.0040, cw 0.51 kg/m")


def test_climb_power_on_six_percent_at_fifteen_km_h() -> None:
    power = sl18.climb_power(15.0, 6.0, RIDER)
    assert power == pytest.approx(248.9, abs=0.5)
    assert sl18.climb_power(40.0, -6.0, RIDER) < 0


def test_virtual_target_scales_with_the_gear_and_stays_in_range() -> None:
    easy = sl18.virtual_target(25.0, 0.6, 6.0, RIDER, 400)
    hard = sl18.virtual_target(25.0, 0.8, 6.0, RIDER, 400)
    assert sl18.TRAINER_MIN_W < easy < hard <= 400
    assert sl18.virtual_target(40.0, 1.0, -6.0, RIDER, 400) == 50
    assert sl18.virtual_target(25.0, 1.0, 6.0, RIDER, 400) == 400


def test_phases_and_numbers() -> None:
    assert sl18.numbers("0, 3,6,7,-2") == [0, 3, 6, 7, -2]
    assert [p.label for p in sl18.slope_phases([0, 6.5], 60)] == [
        "0 %", "6.5 %"]
    speed = sl18.speed_phases([150], [3], 60)
    pairs = [(p.watts, p.grade_pct) for p in speed]
    assert pairs == [(150, None), (None, 3)]
    gears = sl18.virtual_phases([0.7, 1.0], 6.0, 120)
    assert [p.label for p in gears] == ["gear 0.7 on 6 %", "gear 1 on 6 %"]


def test_summary_skips_the_settling_seconds() -> None:
    phases = sl18.slope_phases([0, 3], 4)
    rows = [sl18.Row(t, "0 %", 100 + t, 30.0, 110) for t in range(4)]
    rows += [sl18.Row(4.0, "3 %", None, None)]
    first, second = sl18.summarise(rows, phases, settle=2)
    assert (first.power_w, first.speed_kmh, first.seconds) == (102.5, 30.0, 2)
    assert first.tracking_w == pytest.approx(7.5)
    assert second.power_w is None and second.seconds == 0
    assert sl18.table([first])[1].split() == ["0", "%", "102", "30.0",
                                              "110", "8", "2"]


class StreamingTrainer(FakeTrainer):
    """Sends Indoor Bike Data at 25 km/h and 200 W every 0.2 s."""

    async def start_notify(self, uuid: str, callback: Any) -> None:
        await super().start_notify(uuid, callback)
        if uuid == spike.INDOOR_BIKE:
            asyncio.get_running_loop().create_task(self._stream(callback))

    async def _stream(self, callback: Any) -> None:
        while True:
            callback(FakeChar(spike.INDOOR_BIKE),
                     bytearray.fromhex("4000" "c409" "c800"))
            await asyncio.sleep(0.2)


written: list[bytes] = []


class FakeLink(spike.Trainer):
    def __init__(self, address: str, log: spike.RunLog,
                 live: spike.Live) -> None:
        super().__init__(address, log, live, factory=StreamingTrainer,
                         releaser=no_stale_link)

    async def command(self, payload: bytes,
                      timeout: float = 3.0) -> tuple[int, bytes]:
        written.append(payload)
        return await super().command(payload, timeout)


def run(command: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        *options: str) -> list[dict[str, Any]]:
    written.clear()
    monkeypatch.setattr(spike, "Trainer", FakeLink)
    args: argparse.Namespace = spike.parse_args(
        [command, "--trainer", "AA:BB", "--settle", "0", *options])
    log = spike.RunLog(tmp_path / "log.jsonl")
    asyncio.run(spike.COMMANDS[command](args, log))
    log.close()
    lines = (tmp_path / "log.jsonl").read_text().splitlines()
    return [r for r in map(json.loads, lines) if r.get("kind") == "event"]


def test_slope_sends_each_grade(tmp_path: Path,
                                monkeypatch: pytest.MonkeyPatch) -> None:
    logged = run("slope", tmp_path, monkeypatch, "--grades", "6,-2",
                 "--hold", "1.5")
    sent = [w for w in written if w[0] == codec.SET_SIMULATION]
    assert sent == [codec.simulation_command(codec.Simulation(6.0)),
                    codec.simulation_command(codec.Simulation(-2.0))]
    phases = [e for e in logged if e["name"] == "phase"]
    assert [(p["label"], p["result"]) for p in phases] == [
        ("6 %", codec.SUCCESS), ("-2 %", codec.SUCCESS)]
    summary = next(e for e in logged if e["name"] == "summary")
    assert summary["phases"][0]["speed_kmh"] == pytest.approx(25.0)


def test_virtual_sends_the_gear_s_target(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    logged = run("virtual", tmp_path, monkeypatch, "--gears", "0.6",
                 "--hold", "2.5")
    target = sl18.virtual_target(25.0, 0.6, 6.0, RIDER, 400)
    assert codec.power_command(target) in written
    rows = next(e for e in logged if e["name"] == "rows")["rows"]
    assert rows and all(r["target_w"] == target for r in rows)


def test_speed_runs_erg_then_slope(tmp_path: Path,
                                   monkeypatch: pytest.MonkeyPatch) -> None:
    run("speed", tmp_path, monkeypatch, "--watts", "150", "--grades", "3",
        "--hold", "1")
    wanted = (codec.SET_POWER, codec.SET_SIMULATION)
    ops = [w[0] for w in written if w[0] in wanted]
    assert ops[:2] == [codec.SET_POWER, codec.SET_SIMULATION]
