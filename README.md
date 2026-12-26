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

## Design and implementation

**Domain:** Energy measurement

Convert watts and sampling intervals to kWh, accumulate by device, and round results at report time.

## Data contract and behavior

CSV includes device and watts; --minutes defines the fixed duration of each sample.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Known device totals and empty dataset.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add variable timestamps, metering device adapters and validation of missing samples.
