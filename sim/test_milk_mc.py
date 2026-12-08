"""Checks on the MilkConduct simulation."""
import inspect
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import milk_mc  # noqa: E402
from milkconduct.core import ec_25c  # noqa: E402

S = milk_mc.SETTINGS
RUNS = 300


def run(name):
    return milk_mc.evaluate(S[name], RUNS, 5)


def test_coefficient_does_not_matter_at_25_degrees():
    for a in (0.016, 0.024):
        assert milk_mc.correction_error(a, 25.0) == pytest.approx(0.0, abs=1e-12)


def test_a_wrong_coefficient_hurts_cold_samples_most():
    assert abs(milk_mc.correction_error(0.024, 5.0)) > 0.1
    assert abs(milk_mc.correction_error(0.024, 20.0)) < 0.03


def test_settled_readings_near_room_temperature_are_close():
    assert run("sample at 20-30 degC, read after 2 min")["mean_abs_error_pct"] < 1.5


def test_reading_before_the_temperature_probe_settles_is_wrong_but_repeatable():
    r = run("warm from the udder, read after 10 s")
    assert r["mean_abs_error_pct"] > 8
    assert r["median_cv_of_5_reads_pct"] < 2, "the protocol's spread check would not catch it"


def test_uses_the_kits_own_coefficient():
    assert inspect.signature(ec_25c).parameters["alpha"].default == milk_mc.KIT_ALPHA == 0.02
