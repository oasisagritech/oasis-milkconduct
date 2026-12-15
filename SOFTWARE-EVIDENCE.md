# MilkConduct · software checks

15 December 2026 · Stage: Concept (TRL 2). These are software checks on synthetic data, not a hardware or field result.

**Tested function** — Temperature correction and CSV export. All inputs are synthetic.

## Result

9 automated tests passed. Three synthetic readings at 15, 25 and 35 °C corrected to 5 mS/cm using the assumed coefficient. The existing model also ran 50 repeats per setting with seed 20261215.

## Repeat the run

Run from this project directory using Python 3.13 and pytest. Use NumPy for sensor models and signal simulations, Pillow for AquaGreen, Node.js for browser parity and Drumline, and a C++17 compiler for firmware replay. The combined package includes the tested versions.

```
python -m pytest -q
python sim/replay_export.py synthetic-export.csv
python sim/milk_mc.py --runs 50 --seed 20261215 --output model.json
```

## Evidence still needed

Check actual coefficients and meter agreement across real samples.

Base revision before this release: [675b5d1cec](https://github.com/oasisagritech/oasis-milkconduct/commit/675b5d1cece675532453849d984ec3443a8ceddb). See [test log](software-evidence/run.txt).
