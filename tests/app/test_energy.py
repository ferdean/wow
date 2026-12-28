"""The energy during a ride and on its Summary (SL-17)."""

from pathlib import Path

import pytest

from tests.support.app_rig import AppSession
from wow.core.view import kcal


@pytest.mark.case("T-E2E-06")
@pytest.mark.req("APP-418", "APP-411")
@pytest.mark.asyncio
async def test_the_energy_grows_with_the_work_and_ends_on_the_summary(
        tmp_path: Path) -> None:
    session = AppSession(tmp_path)
    await session.begin("builtin:erg-check")
    await session.until(60.0)
    early = session.app.console.view()["screen"]
    await session.until(120.0)
    later = session.app.console.view()["screen"]
    assert 0 < early["kcal"] < later["kcal"]
    assert later["kcal"] == kcal(session.app.rides.work_kj)
    assert session.command("finish") is None
    summary = session.app.rides.summary
    assert summary is not None
    assert abs(kcal(summary.metrics.work_kj) - later["kcal"]) <= 1
    await session.close()
