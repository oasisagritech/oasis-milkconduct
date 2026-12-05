"""Conductivity correction and simple Brix handling. No IgG estimate on purpose."""


def ec_25c(ec_ms_cm, temp_c, alpha=0.02):
    """Correct a conductivity reading to 25 degC (alpha = fractional change per degC)."""
    if ec_ms_cm < 0:
        raise ValueError("conductivity cannot be negative")
    if not -5 <= temp_c <= 60:
        raise ValueError("temperature outside a plausible range")
    return ec_ms_cm / (1 + alpha * (temp_c - 25))


def check_brix(brix_pct):
    if not 0 <= brix_pct <= 60:
        raise ValueError("Brix outside 0-60")
    return brix_pct
