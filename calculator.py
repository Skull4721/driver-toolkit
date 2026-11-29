"""Load profitability calculator (Driver Toolkit, tool #1, Phase 1).

Asks for a load's details in the terminal and shows what it really pays
after deadhead and fuel.

Run it with:  py calculator.py
"""


# ---------- The math ----------
# Each function does one small job. Keeping the math separate from the
# questions and printing makes it easy to test, and later the web page
# (Phase 2) can reuse these exact functions.

def total_miles(loaded_miles, deadhead_miles):
    """Every mile driven: loaded plus empty."""
    return loaded_miles + deadhead_miles


def fuel_cost(miles, mpg, fuel_price):
    """Gallons burned times price per gallon."""
    gallons = miles / mpg
    return gallons * fuel_price


def net_profit(rate, fuel, tolls, other_costs):
    """What's left of the load rate after costs."""
    return rate - fuel - tolls - other_costs


def per_mile(amount, miles):
    """Any dollar amount divided by miles. Returns 0 if miles is 0."""
    if miles == 0:
        return 0
    return amount / miles


def per_hour(amount, hours):
    """Any dollar amount divided by hours. Returns 0 if hours is 0."""
    if hours == 0:
        return 0
    return amount / hours


def analyze_load(rate, loaded_miles, deadhead_miles, fuel_price, mpg,
                 tolls=0, other_costs=0, hours=0):
    """Run all the math for one load and return the results as a dictionary."""
    miles = total_miles(loaded_miles, deadhead_miles)
    fuel = fuel_cost(miles, mpg, fuel_price)
    net = net_profit(rate, fuel, tolls, other_costs)
    return {
        "total_miles": miles,
        "fuel_cost": fuel,
        "net_profit": net,
        "rate_per_loaded_mile": per_mile(rate, loaded_miles),
        "rate_per_total_mile": per_mile(rate, miles),
        "net_per_mile": per_mile(net, miles),
        "net_per_hour": per_hour(net, hours),
    }


# ---------- Asking questions ----------

def ask_number(question, minimum=0, allow_zero=True):
    """Keep asking until the driver types a valid number.

    Handles letters, blanks, '$' and commas (so '$1,800' works),
    negative numbers, and zero where zero makes no sense (like MPG).
    """
    while True:
        answer = input(question).strip().replace("$", "").replace(",", "")
        try:
            number = float(answer)
        except ValueError:
            print("  Please type a number, like 1800 or 4.25.")
            continue
        if number < minimum:
            print(f"  Can't be less than {minimum}.")
            continue
        if number == 0 and not allow_zero:
            print("  Can't be zero.")
            continue
        return number


# ---------- Showing results ----------

def money(amount):
    """Format a number as dollars: 1400 -> $1,400.00"""
    sign = "-" if amount < 0 else ""
    return f"{sign}${abs(amount):,.2f}"


def print_report(results, hours):
    print()
    print("========== LOAD REPORT ==========")
    print(f"Total miles:           {results['total_miles']:,.0f}")
    print(f"Fuel cost:             {money(results['fuel_cost'])}")
    print(f"Net profit:            {money(results['net_profit'])}")
    print(f"Rate per loaded mile:  {money(results['rate_per_loaded_mile'])}")
    print(f"Rate per total mile:   {money(results['rate_per_total_mile'])}")
    print(f"Net per mile:          {money(results['net_per_mile'])}")
    if hours > 0:
        print(f"Net per hour:          {money(results['net_per_hour'])}")
    print("=================================")


# ---------- The program ----------

def main():
    print("Load Profitability Calculator")
    print("(Type numbers only. Press Ctrl+C to quit.)")
    print()

    rate = ask_number("Load rate ($): ")
    loaded = ask_number("Loaded miles: ", allow_zero=False)
    deadhead = ask_number("Deadhead miles: ")
    fuel_price = ask_number("Fuel price per gallon ($): ")
    mpg = ask_number("Truck MPG: ", allow_zero=False)
    tolls = ask_number("Tolls ($, 0 if none): ")
    other = ask_number("Other costs ($, 0 if none): ")
    hours = ask_number("Estimated hours (0 to skip): ")

    results = analyze_load(rate, loaded, deadhead, fuel_price, mpg,
                           tolls, other, hours)
    print_report(results, hours)


# This line means: only run main() when you start this file directly
# (py calculator.py), not when another file imports it (like the tests).
if __name__ == "__main__":
    main()