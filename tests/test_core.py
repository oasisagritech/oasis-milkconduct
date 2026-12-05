import pytest
from milkconduct.core import ec_25c, check_brix


def test_at_25_no_change():
    assert ec_25c(5.0, 25.0) == pytest.approx(5.0)


def test_warm_sample_reads_higher_so_correction_lowers_it():
    assert ec_25c(6.0, 35.0) == pytest.approx(6.0 / 1.2)


def test_bad_values():
    with pytest.raises(ValueError):
        ec_25c(-1, 25)
    with pytest.raises(ValueError):
        check_brix(80)
