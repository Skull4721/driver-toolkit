# Driver Toolkit

Tools for truck drivers, built by a truck driver. I drive a semi full time, so new tools get added as time allows. https://drivertoolkit.streamlit.app/

## Tool #1: Load Profitability Calculator

A load's rate doesn't tell you what it really pays. This calculator takes the rate, loaded and deadhead miles, fuel, and other costs, and shows what the load actually nets you per mile and per hour.

### What it calculates

- Total miles (loaded + deadhead)
- Fuel cost
- Net profit after fuel, tolls, and other costs
- Rate per loaded mile and per total mile
- Net per mile and net per hour

### Example

```
Load rate ($): 1800
Loaded miles: 600
Deadhead miles: 100
Fuel price per gallon ($): 4
Truck MPG: 7
Tolls ($, 0 if none): 0
Other costs ($, 0 if none): 0
Estimated hours (0 to skip): 14

========== LOAD REPORT ==========
Total miles:           700
Fuel cost:             $400.00
Net profit:            $1,400.00
Rate per loaded mile:  $3.00
Rate per total mile:   $2.57
Net per mile:          $2.00
Net per hour:          $100.00
=================================
```

The calculator rejects bad input (letters, negative numbers, zero MPG) and accepts entries like `$1,800`.

### How to run it

Simple version- copy and paste or enter the following link in any browser. https://drivertoolkit.streamlit.app/

Requires Python 3.

```
py calculator.py
```

On Mac or Linux, use `python3 calculator.py`.

### Tests

The math is covered by automated tests using pytest.

```
py -m pip install pytest
py -m pytest
```

## Built with

- Python
- pytest

## Roadmap

- [x] Load profitability calculator (terminal version)
- [ ] Web version with saved load history (Django)
- [ ] Expense and IFTA tracker
- [ ] HOS and trip planner
- [ ] Truck parking finder
