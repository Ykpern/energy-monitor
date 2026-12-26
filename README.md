# Energy Consumption Monitor

Integrate sampled power readings to estimate kWh and compare total and per-device energy usage. Assumes constant sampling intervals and uses synthetic power data.

## Run

```sh
python app.py sample.csv --minutes 15
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.
