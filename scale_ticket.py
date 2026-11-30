"""Scale ticket reader (Driver Toolkit, tool: scale ticket scanner).

Pulls axle weights out of scale ticket text, checks them against limits,
and suggests how to fix an overweight axle by sliding tandems or the
fifth wheel.

The OCR (turning a photo into text) lives in the web page. This file only
works with text and numbers, so it's easy to test.
"""

import math
import re

# Default limits in pounds. Federal limits are 80,000 gross and 34,000 per
# tandem. Steer limits depend on the truck's tire and axle ratings, so
# 12,000 is only a common starting point; drivers can change it.
DEFAULT_LIMITS = {
    "steer": 12000,
    "drive": 34000,
    "trailer": 34000,
    "gross": 80000,
}

# Rough pounds moved per hole or notch. Real numbers vary by trailer,
# load, and spacing, so the app treats these as estimates drivers can set.
DEFAULT_LBS_PER_TANDEM_HOLE = 250
DEFAULT_LBS_PER_FIFTH_WHEEL_NOTCH = 500

# Words that start each line on a ticket. Several spellings each, because
# OCR on a phone photo often drops or mangles words.
LABELS = {
    "steer": ["steer axle", "steer", "steering"],
    "drive": ["drive axle", "drive axles", "drives", "drive"],
    "trailer": ["trailer axle", "trailer axles", "trailer tandems", "trailer"],
    "gross": ["gross weight", "gross wt", "gross", "total"],
}

# A weight like 11,520 or 11520 or 11.520 (some OCR reads commas as dots).
NUMBER = r"(\d{1,3}(?:[,.]\d{3})+|\d{4,6})"


def clean_ocr_text(text):
    """Fix common OCR mistakes inside numbers: O->0, l/I->1, S->5."""
    fixes = {"O": "0", "o": "0", "l": "1", "I": "1", "S": "5"}

    def fix_token(match):
        token = match.group(0)
        # Only fix tokens that are mostly digits already, like '3O,88O'.
        digits = sum(c.isdigit() for c in token)
        if digits >= len(token) / 2:
            return "".join(fixes.get(c, c) for c in token)
        return token

    return re.sub(r"[0-9OolIS,.]{4,}", fix_token, text)


def to_pounds(raw):
    """'33,880' or '33.880' or '33880' -> 33880"""
    return int(raw.replace(",", "").replace(".", ""))


# Weights outside these ranges are almost surely something else, like a
# trailer number or a ticket number, so they get ignored.
SENSIBLE_RANGE = {
    "steer": (5000, 25000),
    "drive": (5000, 50000),
    "trailer": (5000, 50000),
    "gross": (15000, 120000),
}


def find_weight(lines, key):
    """Find one weight. Tries the most specific label first ('steer axle'
    before 'steer'), and prefers lines that say 'lb'."""
    low, high = SENSIBLE_RANGE[key]
    for word in LABELS[key]:
        # \b means a whole word, so 'drive' won't match 'driver'.
        pattern = r"\b" + re.escape(word) + r"\b"
        found = []
        for line in lines:
            if re.search(pattern, line):
                for raw in re.findall(NUMBER, line):
                    pounds = to_pounds(raw)
                    if low <= pounds <= high:
                        found.append((line, pounds))
                        break
        if found:
            with_lb = [p for line, p in found if "lb" in line]
            return with_lb[0] if with_lb else found[0][1]
    return None


def parse_weights(text):
    """Find steer, drive, trailer, and gross weights in ticket text.

    Returns a dict like {"steer": 11520, "drive": 33880, ...}.
    Any weight it can't find is None, so the page can ask the driver.
    """
    lines = clean_ocr_text(text).lower().splitlines()
    weights = {key: find_weight(lines, key) for key in LABELS}

    axle_keys = ["steer", "drive", "trailer"]
    missing = [k for k in axle_keys if weights[k] is None]

    # If gross is missing but the three axles were found, add them up.
    if weights["gross"] is None and not missing:
        weights["gross"] = sum(weights[k] for k in axle_keys)

    # If one axle was misread but gross and the other two are good,
    # work it out: missing axle = gross - the other two.
    elif weights["gross"] is not None and len(missing) == 1:
        key = missing[0]
        others = sum(weights[k] for k in axle_keys if k != key)
        guess = weights["gross"] - others
        low, high = SENSIBLE_RANGE[key]
        if low <= guess <= high:
            weights[key] = guess

    return weights


def adds_up(weights, tolerance=20):
    """True if the three axles add up to the gross (within a few pounds).
    If not, something was probably misread and the driver should check."""
    keys = ["steer", "drive", "trailer", "gross"]
    if any(weights.get(k) is None for k in keys):
        return True  # nothing to compare yet
    axles = weights["steer"] + weights["drive"] + weights["trailer"]
    return abs(axles - weights["gross"]) <= tolerance


def check_weights(weights, limits=None):
    """Compare each weight to its limit.

    Returns a list of rows: (name, weight, limit, pounds_over).
    pounds_over is negative when under the limit.
    """
    limits = limits or DEFAULT_LIMITS
    rows = []
    for key in ["steer", "drive", "trailer", "gross"]:
        weight = weights.get(key)
        if weight is None:
            continue
        rows.append((key, weight, limits[key], weight - limits[key]))
    return rows


def suggest_fix(weights, limits=None,
                lbs_per_hole=DEFAULT_LBS_PER_TANDEM_HOLE,
                lbs_per_notch=DEFAULT_LBS_PER_FIFTH_WHEEL_NOTCH):
    """Suggest how to get legal. Returns a list of plain-English tips.

    Sliding trailer tandems moves weight between the drives and the
    trailer axles. Sliding the fifth wheel moves weight between the steer
    and the drives. Neither changes the gross.
    """
    limits = limits or DEFAULT_LIMITS
    w = weights
    if any(w.get(k) is None for k in ["steer", "drive", "trailer", "gross"]):
        return ["Fill in all four weights to get advice."]

    over = {k: w[k] - limits[k] for k in limits}
    tips = []

    if over["gross"] > 0:
        return [f"Gross is {over['gross']:,} lbs over. Sliding won't fix "
                "that. Weight has to come off (or check fuel level)."]

    # Drives vs. trailer: slide the trailer tandems.
    if over["drive"] > 0 and over["trailer"] > 0:
        tips.append("Drives and trailer are both over. Sliding can't fix "
                    "both; the load needs to be reworked.")
    elif over["drive"] > 0:
        room = -over["trailer"]
        holes = math.ceil(over["drive"] / lbs_per_hole)
        if over["drive"] <= room:
            tips.append(f"Drives are {over['drive']:,} lbs over. Slide the "
                        f"trailer tandems FORWARD about {holes} hole(s), "
                        "then reweigh.")
        else:
            tips.append(f"Drives are {over['drive']:,} lbs over, but the "
                        f"trailer only has {room:,} lbs of room. Sliding "
                        "alone won't fix it.")
    elif over["trailer"] > 0:
        room = -over["drive"]
        holes = math.ceil(over["trailer"] / lbs_per_hole)
        if over["trailer"] <= room:
            tips.append(f"Trailer is {over['trailer']:,} lbs over. Slide "
                        f"the trailer tandems BACK about {holes} hole(s), "
                        "then reweigh.")
        else:
            tips.append(f"Trailer is {over['trailer']:,} lbs over, but the "
                        f"drives only have {room:,} lbs of room. Sliding "
                        "alone won't fix it.")

    # Steer vs. drives: slide the fifth wheel.
    if over["steer"] > 0:
        notches = math.ceil(over["steer"] / lbs_per_notch)
        tips.append(f"Steer is {over['steer']:,} lbs over. Slide the fifth "
                    f"wheel BACK about {notches} notch(es), then reweigh. "
                    "This adds weight to the drives.")

    if not tips:
        tips.append("All axles are legal. You're good to go.")
    tips.append("Estimates only. Always reweigh after sliding.")
    return tips