"""Tests for scale_ticket.py. Run with:  py -m pytest"""

from scale_ticket import (adds_up, check_weights, clean_ocr_text,
                          parse_weights, suggest_fix)

TICKET = """
CAT SCALE COMPANY
WEIGH TICKET 123456
TRUCK 4417   TRAILER 531234
DRIVER  J BAILEY
STEER AXLE      11,520 LB
DRIVE AXLE      34,880 LB
TRAILER AXLE    32,040 LB
GROSS WEIGHT    78,440 LB
"""


def test_reads_all_weights():
    w = parse_weights(TICKET)
    assert w == {"steer": 11520, "drive": 34880, "trailer": 32040,
                 "gross": 78440}


def test_ignores_trailer_number_and_driver_line():
    # 531234 is a trailer number, not a weight; 'DRIVER' is not 'DRIVE'
    w = parse_weights(TICKET)
    assert w["trailer"] == 32040
    assert w["drive"] == 34880


def test_fixes_ocr_mistakes():
    assert clean_ocr_text("3O,88O") == "30,880"
    w = parse_weights("STEER AXLE 1l,52O LB")
    assert w["steer"] == 11520


def test_adds_up_gross_if_missing():
    w = parse_weights("STEER 12000 LB\nDRIVE 33000 LB\nTRAILER 33000 LB")
    assert w["gross"] == 78000


def test_missing_weight_is_none():
    w = parse_weights("STEER AXLE 11,520 LB")
    assert w["drive"] is None


def test_check_weights_flags_drives():
    rows = check_weights(parse_weights(TICKET))
    drive = [r for r in rows if r[0] == "drive"][0]
    assert drive[3] == 880  # 880 lbs over 34,000


def test_suggests_sliding_tandems_forward():
    tips = suggest_fix(parse_weights(TICKET))
    assert "FORWARD" in tips[0]
    assert "4 hole" in tips[0]  # 880 / 250 per hole, rounded up


def test_gross_over_cannot_slide():
    w = {"steer": 12000, "drive": 34000, "trailer": 35000, "gross": 81000}
    assert "Sliding won't fix" in suggest_fix(w)[0]


def test_works_out_misread_axle_from_gross():
    # OCR read steer as 41,520 (too heavy for a steer), so it's ignored
    # and worked out from gross instead.
    text = TICKET.replace("11,520", "41,520")
    assert parse_weights(text)["steer"] == 11520


def test_adds_up_catches_bad_reads():
    good = {"steer": 11520, "drive": 34880, "trailer": 32040, "gross": 78440}
    bad = {"steer": 11520, "drive": 38880, "trailer": 32040, "gross": 78440}
    assert adds_up(good)
    assert not adds_up(bad)


def test_all_legal():
    w = {"steer": 11000, "drive": 33000, "trailer": 33000, "gross": 77000}
    assert "legal" in suggest_fix(w)[0]