"""Load Calculator web app (Driver Toolkit).

A phone-friendly page for the load calculator. The math comes straight
from calculator.py; this file only handles the screen.

Run it on your laptop with:  py -m streamlit run app.py
"""

import streamlit as st

from calculator import analyze_load, money

st.set_page_config(page_title="Load Calculator", page_icon="🚛", layout="centered")

st.title("🚛 Load Calculator")
st.caption("See what a load really pays after deadhead and fuel.")
st.page_link("pages/1_Scale_Ticket.py", label="Check a scale ticket",
             icon="⚖️")

# ---------- Inputs ----------
# Everything goes in a form, so the math only runs when Calculate is tapped
# (not after every number typed).

with st.form("load_form"):
    rate = st.number_input("Load rate ($)", min_value=0.0, value=None,
                           step=50.0, placeholder="e.g. 1800")
    loaded = st.number_input("Loaded miles", min_value=0.0, value=None,
                             step=10.0, placeholder="e.g. 600")
    deadhead = st.number_input("Deadhead miles", min_value=0.0, value=0.0,
                               step=10.0)

    col1, col2 = st.columns(2)
    with col1:
        fuel_price = st.number_input("Fuel ($/gal)", min_value=0.0,
                                     value=4.00, step=0.10, format="%.2f")
    with col2:
        mpg = st.number_input("Truck MPG", min_value=1.0, value=6.5,
                              step=0.1, format="%.1f")

    with st.expander("More costs (optional)"):
        tolls = st.number_input("Tolls ($)", min_value=0.0, value=0.0, step=5.0)
        other = st.number_input("Other costs ($)", min_value=0.0, value=0.0,
                                step=5.0)
        hours = st.number_input("Estimated hours", min_value=0.0, value=0.0,
                                step=1.0)

    with st.expander("My minimum"):
        minimum = st.number_input("Lowest net per mile I'll take ($)",
                                  min_value=0.0, value=1.50, step=0.05,
                                  format="%.2f")

    submitted = st.form_submit_button("Calculate", type="primary",
                                      use_container_width=True)

# ---------- Results ----------

if submitted:
    if rate is None or loaded is None:
        st.error("Enter the load rate and loaded miles.")
    elif loaded == 0:
        st.error("Loaded miles can't be zero.")
    else:
        r = analyze_load(rate, loaded, deadhead, fuel_price, mpg,
                         tolls, other, hours)

        # The verdict first, big and colored, because it's the answer.
        if r["net_per_mile"] >= minimum:
            st.success(f"✅ Worth it: {money(r['net_per_mile'])} net per mile")
        else:
            st.error(f"❌ Below your minimum: {money(r['net_per_mile'])} "
                     f"net per mile (you want {money(minimum)})")

        col1, col2 = st.columns(2)
        col1.metric("Net profit", money(r["net_profit"]))
        col2.metric("Fuel cost", money(r["fuel_cost"]))

        col3, col4 = st.columns(2)
        col3.metric("Rate / loaded mile", money(r["rate_per_loaded_mile"]))
        col4.metric("Rate / total mile", money(r["rate_per_total_mile"]))

        col5, col6 = st.columns(2)
        col5.metric("Total miles", f"{r['total_miles']:,.0f}")
        if hours > 0:
            col6.metric("Net / hour", money(r["net_per_hour"]))