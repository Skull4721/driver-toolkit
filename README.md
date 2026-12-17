# Driver Toolkit

A browser-based toolkit for truck drivers, with a load calculator and scale ticket scanner.

**Try it:** https://drivertoolkit.streamlit.app/

On your phone, open the link and choose **Add to Home Screen** to use it like an app.

## Tools

### Scale Ticket Check

Snap a photo of a CAT scale ticket. The app reads the steer, drive, trailer, and gross weights, checks them against the configured limits, and estimates possible adjustments.

- Reads weights from a phone photo using OCR (Tesseract)
- Flags each axle as legal or over, and by how much
- Suggests how many holes to slide the trailer tandems, or notches to slide the fifth wheel
- Catches misreads: if one axle reads wrong, it works it out from the gross and the other two axles, and warns when the numbers don't add up
- Limits are adjustable, since steer ratings, states, and permits vary
- Weights can be typed in by hand if there's no photo

Federal limits are 80,000 lbs gross and 34,000 lbs per tandem. Slide advice is an estimate; always reweigh.

### Load Calculator

Calculates estimated load profitability after deadhead, fuel, and other entered costs.

- Total miles, fuel cost, and net profit after tolls and other costs
- Rate per loaded mile, rate per total mile, net per mile, and net per hour
- Set your own minimum net per mile and get a clear green "worth it" or red "below your minimum"

## How it's built

- **Python** for all the logic
- **Streamlit** for the phone-friendly web app, hosted on Streamlit Community Cloud
- **Tesseract OCR** (through pytesseract and Pillow) to read scale ticket photos
- **pytest** with 16 automated tests covering the math and the ticket reader

The logic lives in plain Python files with no screen code, so it's easy to test and reuse:

| File | What it does |
| --- | --- |
| `calculator.py` | Load math (also runs as a terminal program) |
| `scale_ticket.py` | Reads weights from ticket text, checks limits, suggests fixes |
| `app.py` | Load Calculator page |
| `pages/1_Scale_Ticket.py` | Scale Ticket Check page |
| `test_*.py` | Automated tests |

## Run it yourself

Requires Python 3.

```
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Run the tests:

```
py -m pip install pytest
py -m pytest
```

Reading photos on your own computer also needs Tesseract installed. Without it, you can still type weights in by hand.

## Roadmap

- [x] Load profitability calculator
- [x] Phone-friendly web app
- [x] Scale ticket scanner with OCR
- [ ] HOS planner: see when your break, 11-hour, 14-hour, and 70-hour limits hit
- [ ] Trip planner: where your break and shutdown land on your route
- [ ] Truck stops and free parking near those points
- [ ] Saved history and driver accounts
- [ ] Mobile app for iPhone and Android