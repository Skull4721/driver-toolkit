"""Tests for calculator.py. Run with:  py -m pytest
(Install pytest first, one time:  py -m pip install pytest)
"""

from calculator import analyze_load, fuel_cost, money, per_mile, total_miles


def test_total_miles():
    assert total_miles(600, 100) == 700


def test_fuel_cost():
    # 700 miles at 7 MPG = 100 gallons; 100 gallons at $4.00 = $400
    assert fuel_cost(700, 7, 4.00) == 400


def test_full_load():
    # The check load from the build plan
    r = analyze_load(rate=1800, loaded_miles=600, deadhead_miles=100,
                     fuel_price=4.00, mpg=7, hours=14)
    assert r["total_miles"] == 700
    assert r["fuel_cost"] == 400
    assert r["net_profit"] == 1400
    assert r["rate_per_loaded_mile"] == 3.00
    assert r["net_per_mile"] == 2.00
    assert r["net_per_hour"] == 100


def test_zero_miles_does_not_crash():
    assert per_mile(500, 0) == 0


def test_money_format():
    assert money(1400) == "$1,400.00"
    assert money(-25.5) == "-$25.50"