"""Scale Ticket Check page (Driver Toolkit).

Snap a photo of a scale ticket, read the weights, check them against
limits, and get advice on sliding tandems or the fifth wheel.
"""

import os

import streamlit as st
from PIL import Image, ImageFilter, ImageOps

from scale_ticket import (DEFAULT_LBS_PER_FIFTH_WHEEL_NOTCH,
                          DEFAULT_LBS_PER_TANDEM_HOLE, DEFAULT_LIMITS,
                          adds_up, check_weights, parse_weights, suggest_fix)

st.set_page_config(page_title="Scale Ticket Check", page_icon="⚖️",
                   layout="centered")

st.title("⚖️ Scale Ticket Check")
st.caption("Snap your scale ticket. See if you're legal and how to fix it.")


# ---------- Reading the photo (OCR) ----------

def find_tesseract():
    """Load the OCR tool. Returns None if it isn't installed."""
    try:
        import pytesseract
    except ImportError:
        return None
    # Windows installs Tesseract here but often doesn't add it to PATH.
    windows_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(windows_path):
        pytesseract.pytesseract.tesseract_cmd = windows_path
    try:
        pytesseract.get_tesseract_version()
    except Exception:
        return None
    return pytesseract


def clean_up_photo(image):
    """Make a phone photo easier to read: right way up, gray, bigger,
    stronger contrast, sharper."""
    image = ImageOps.exif_transpose(image)
    image = ImageOps.grayscale(image)
    scale = max(1, 2000 / max(image.size))
    image = image.resize((int(image.width * scale), int(image.height * scale)))
    image = ImageOps.autocontrast(image)
    return image.filter(ImageFilter.SHARPEN)


@st.cache_data(show_spinner="Reading ticket...")
def read_ticket(image_bytes):
    """Photo bytes -> weights dict. Cached so it only runs once per photo."""
    import io
    ocr = find_tesseract()
    image = clean_up_photo(Image.open(io.BytesIO(image_bytes)))
    text = ocr.image_to_string(image, config="--psm 6")
    return parse_weights(text)


ocr = find_tesseract()

photo = st.file_uploader("Take or upload a photo of your ticket",
                         type=["jpg", "jpeg", "png"])

weights = {"steer": None, "drive": None, "trailer": None, "gross": None}
photo_id = "none"

if photo is not None:
    photo_id = f"{photo.name}-{photo.size}"
    st.image(photo, width=250)
    if ocr is None:
        st.info("Photo reading isn't set up here. Type the weights below.")
    else:
        weights = read_ticket(photo.getvalue())
        found = sum(w is not None for w in weights.values())
        if found == 4:
            st.success("Read all 4 weights. Double-check them below.")
        else:
            st.warning(f"Read {found} of 4 weights. Fill in the rest below.")


# ---------- Settings ----------

with st.expander("Limits and settings"):
    st.caption("Federal: 80,000 gross, 34,000 per tandem. Steer depends on "
               "your truck's tire and axle ratings. States and permits vary.")
    limits = {
        "steer": st.number_input("Steer limit (lbs)", min_value=0,
                                 value=DEFAULT_LIMITS["steer"], step=100),
        "drive": st.number_input("Drive limit (lbs)", min_value=0,
                                 value=DEFAULT_LIMITS["drive"], step=100),
        "trailer": st.number_input("Trailer limit (lbs)", min_value=0,
                                   value=DEFAULT_LIMITS["trailer"], step=100),
        "gross": st.number_input("Gross limit (lbs)", min_value=0,
                                 value=DEFAULT_LIMITS["gross"], step=100),
    }
    per_hole = st.number_input("Lbs moved per tandem hole (estimate)",
                               min_value=50,
                               value=DEFAULT_LBS_PER_TANDEM_HOLE, step=25)
    per_notch = st.number_input("Lbs moved per fifth wheel notch (estimate)",
                                min_value=50,
                                value=DEFAULT_LBS_PER_FIFTH_WHEEL_NOTCH,
                                step=25)


# ---------- Weights (filled from the photo, or typed in) ----------

st.subheader("Weights")
col1, col2 = st.columns(2)
names = {"steer": "Steer", "drive": "Drives", "trailer": "Trailer",
         "gross": "Gross"}
entered = {}
for i, key in enumerate(["steer", "drive", "trailer", "gross"]):
    column = col1 if i % 2 == 0 else col2
    # The key includes the photo, so a new photo refills the boxes.
    entered[key] = column.number_input(
        f"{names[key]} (lbs)", min_value=0, value=weights[key], step=10,
        placeholder="e.g. 34000", key=f"{key}-{photo_id}")


# ---------- Results ----------

if all(entered[k] is not None for k in ["steer", "drive", "trailer"]):
    if entered["gross"] is None:
        entered["gross"] = entered["steer"] + entered["drive"] + entered["trailer"]

    if not adds_up(entered):
        st.warning("The axles don't add up to the gross. One number may be "
                   "misread. Check them against the ticket.")

    st.subheader("Result")
    for key, weight, limit, over in check_weights(entered, limits):
        if over > 0:
            st.error(f"❌ {names[key]}: {weight:,} lbs ({over:,} over {limit:,})")
        else:
            st.success(f"✅ {names[key]}: {weight:,} lbs ({-over:,} under)")

    st.subheader("What to do")
    for tip in suggest_fix(entered, limits, per_hole, per_notch):
        st.markdown(f"- {tip}")
else:
    st.caption("Enter steer, drive, and trailer weights to see results.")