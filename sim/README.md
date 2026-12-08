# MilkConduct virtual build

MilkConduct has no device code yet, so the virtual build tests the part that exists: the
correction to 25 °C in `src/milkconduct/core.py` and the field protocol. Simulated milk and
colostrum samples (3.5–8 mS/cm at 25 °C) are measured five times, re-seating the probes each time
as the protocol says, by a modelled conductivity cell and a food-safe temperature probe that takes
time to reach the sample's temperature. Each reading goes through the kit's own `ec_25c` and the
mean is compared with the sample's true conductivity at 25 °C.

Nothing here is measured. It shows where the design is weak before parts are bought.

    python -m pytest -q          # includes sim/test_milk_mc.py
    python sim/milk_mc.py        # a few seconds

## What it found (2026-12-08)

**1. Read only once the temperature has settled.** The correction uses the temperature probe's
reading. A stainless probe takes tens of seconds to reach the sample. Read 10 s after seating it in
colostrum fresh from the udder, it still reads several degrees low, and the corrected value comes
out 11% high. The five readings still agree within about 1%, so the protocol's spread check cannot
catch it. Add to the protocol: wait until the temperature changes by less than 0.1 °C over 10 s
(about 2 minutes for a 20 s probe), then read.

| Sample | Read after | Mean error | 1 session in 10 off by more than | Spread of 5 reads |
| --- | --- | --- | --- | --- |
| 20–30 °C | 2 min | 0.8% | 1.6% | 0.9% |
| 20–30 °C | 10 s | 2.6% | 4.9% | 1.0% |
| 35–39 °C (fresh from the udder) | 2 min | 1.0% | 2.1% | 0.9% |
| 35–39 °C | **10 s** | **11%** | 13% | 1.3% |
| 4–8 °C (from the fridge) | 2 min | 2.0% | 3.9% | 0.9% |

**2. Measure samples between 20 and 30 °C.** The 2%/°C coefficient is a default; milk's own
coefficient is not known here. If it is really 1.6% or 2.4%/°C, a sample read at 20–30 °C is off by
at most about 2%, but one read straight from the fridge at 5 °C is off by 13%, and the same milk
read cold one day and warm the next would differ by up to 18%. That defeats the purpose of
correcting to 25 °C. With the coefficient anywhere in 1.6–2.4%/°C, fridge samples averaged 3.8%
error (7% for 1 in 10) against 1.6% for warm samples.

Error of `ec_25c` from the coefficient alone (temperature read perfectly):

| Milk's real coefficient | 5 °C | 15 °C | 20 °C | 30 °C | 37 °C |
| --- | --- | --- | --- | --- | --- |
| 1.6%/°C | +13.3% | +5.0% | +2.2% | −1.8% | −3.9% |
| 1.8%/°C | +6.7% | +2.5% | +1.1% | −0.9% | −1.9% |
| 2.2%/°C | −6.7% | −2.5% | −1.1% | +0.9% | +1.9% |
| 2.4%/°C | −13.3% | −5.0% | −2.2% | +1.8% | +3.9% |

**3. Measure the coefficient once per species.** Read one well-mixed sample at 15 °C and again at
35 °C, after the temperature settles each time. With R = EC at 35 °C ÷ EC at 15 °C, the coefficient
is (R − 1) / (10 × (R + 1)). Pass it to `ec_25c` as `alpha`.

## Assumptions

| Item | Value | Basis |
| --- | --- | --- |
| Samples | 3.5–8 mS/cm at 25 °C; milk's coefficient 1.8–2.2%/°C (or 1.6–2.4%) | assumed; the kit's 2% is a default for dilute solutions |
| Temperature probe | ±0.5 °C (uniform); time constant 20 s; rinsed and at room temperature between readings | assumed for a stainless food-safe probe |
| Conductivity cell | ±1% residual calibration error; 1% per re-seating (bubbles, fat film, position) | assumed |
| Cup | drifts toward a 25 °C room with a 15-minute time constant; one minute per re-seat | assumed |
