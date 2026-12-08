"""Virtual build of MilkConduct: simulated milk and colostrum samples read by a modelled conductivity
cell and temperature probe, corrected to 25 degC with the kit's own ec_25c (src/milkconduct/core.py).

    python sim/milk_mc.py               # 2,000 simulated 5-reading sessions per setting, seconds
    python sim/milk_mc.py --runs 10000

It asks how far the corrected value is from the sample's true conductivity at 25 degC, and how
much the field protocol's five re-seated readings spread. Milk behaviour and sensor errors are
assumptions (see sim/README.md); nothing here is measured.
"""
import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from milkconduct.core import ec_25c  # noqa: E402

KIT_ALPHA = 0.02                       # ec_25c default


def correction_error(true_alpha, temp_c, kit_alpha=KIT_ALPHA):
    """Fractional error of ec_25c when the milk's real temperature coefficient differs from the kit's.
    Temperature read perfectly; only the coefficient is wrong."""
    ec_at_t = 1.0 * (1 + true_alpha * (temp_c - 25))       # a sample of 1 mS/cm at 25 degC
    return ec_25c(ec_at_t, temp_c, kit_alpha) - 1.0


@dataclass(frozen=True)
class Session:
    sample_c: tuple = (20.0, 30.0)     # sample temperature when measured
    room_c: float = 25.0
    read_after_s: float = 120.0        # how long after seating the probes the reading is taken
    probe_tau_s: float = 20.0          # temperature probe response (stainless food-safe probe)
    probe_offset_u: float = 0.5        # temperature probe accuracy (uniform ±), degC
    true_alpha: tuple = (0.018, 0.022) # the milk's real temperature coefficient
    cell_gain_u: float = 0.01          # residual calibration error after a standard (uniform ±)
    reseat_sd: float = 0.01            # bubbles, fat film and position each time the probes go back in


SETTINGS = {
    "sample at 20-30 degC, read after 2 min": Session(),
    "sample at 20-30 degC, read after 10 s": Session(read_after_s=10),
    "warm from the udder (35-39 degC), read after 2 min": Session(sample_c=(35, 39)),
    "warm from the udder, read after 10 s": Session(sample_c=(35, 39), read_after_s=10),
    "from the fridge (4-8 degC), read after 2 min": Session(sample_c=(4, 8)),
    "warm from the udder, milk alpha 0.016-0.024": Session(sample_c=(35, 39), true_alpha=(0.016, 0.024)),
    "from the fridge, milk alpha 0.016-0.024": Session(sample_c=(4, 8), true_alpha=(0.016, 0.024)),
}


def session(rng, s: Session, n_reads=5):
    """One field-protocol session: one sample, five re-seated readings. Returns (true EC25, list of
    corrected readings)."""
    ec25 = rng.uniform(3.5, 8.0)                     # milk to colostrum, mS/cm at 25 degC
    alpha = rng.uniform(*s.true_alpha)
    gain = 1 + rng.uniform(-s.cell_gain_u, s.cell_gain_u)
    offset = rng.uniform(-s.probe_offset_u, s.probe_offset_u)
    temp = rng.uniform(*s.sample_c)
    cup_tau = 900.0                                  # a small cup drifts toward room temperature
    readings = []
    for _ in range(n_reads):
        # Between readings the probe is rinsed and sits at room temperature, then goes back in.
        temp = s.room_c + (temp - s.room_c) * math.exp(-60.0 / cup_tau)   # a minute per re-seat
        sample_t = s.room_c + (temp - s.room_c) * math.exp(-s.read_after_s / cup_tau)
        probe_t = sample_t + (s.room_c - sample_t) * math.exp(-s.read_after_s / s.probe_tau_s) + offset
        ec_raw = ec25 * (1 + alpha * (sample_t - 25)) * gain * (1 + rng.normal(0, s.reseat_sd))
        readings.append(ec_25c(ec_raw, min(max(probe_t, -5), 60)))
    return ec25, readings


def evaluate(s: Session, runs: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    err, cv = [], []
    for _ in range(runs):
        truth, r = session(rng, s)
        r = np.array(r)
        err.append(abs(r.mean() / truth - 1) * 100)
        cv.append(r.std(ddof=1) / r.mean() * 100)
    err, cv = np.array(err), np.array(cv)
    return {"mean_abs_error_pct": float(err.mean()), "p90_abs_error_pct": float(np.quantile(err, 0.9)),
            "median_cv_of_5_reads_pct": float(np.median(cv))}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=20261208)
    parser.add_argument("--output", type=Path, default=HERE / "results" / "milk_mc.json")
    args = parser.parse_args(argv)
    report = {"note": "Predicted from assumed milk behaviour and sensor errors; not measured.",
              "runs": args.runs, "seed": args.seed, "coefficient_error_pct": {}, "sessions": {}}
    print("ec_25c error (%) when the milk's coefficient differs from 0.02, temperature read perfectly")
    temps = (5, 15, 20, 30, 37)
    print("  true alpha " + "".join(f"{t:>8d} C" for t in temps))
    for a in (0.016, 0.018, 0.020, 0.022, 0.024):
        row = {t: correction_error(a, t) * 100 for t in temps}
        report["coefficient_error_pct"][f"{a:.3f}"] = row
        print(f"  {a:10.3f} " + "".join(f"{v:+9.1f}%" for v in row.values()))
    print("\nFive re-seated readings, mean corrected to 25 degC versus the truth")
    for name, s in SETTINGS.items():
        r = evaluate(s, args.runs, args.seed)
        report["sessions"][name] = {"session": asdict(s), **r}
        print(f"  {name:52s} mean |err| {r['mean_abs_error_pct']:5.1f}%   p90 {r['p90_abs_error_pct']:5.1f}%   "
              f"spread (CV) {r['median_cv_of_5_reads_pct']:4.1f}%")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nwrote {args.output}")
    return report


if __name__ == "__main__":
    main()
