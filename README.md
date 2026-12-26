# Energy Consumption Monitor

Converting device power measurements into energy provides a simple way to inspect consumption and a configured allowance. The model treats watts and sampling time as explicit units.

[![Tests](https://github.com/Ykpern/energy-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/energy-monitor/actions/workflows/tests.yml)

## The half-hour sample energy budget

Two 1,000 W heater readings and one 100 W lamp reading use 30-minute intervals. The estimated total is 1.05 kWh and crosses the 1 kWh example budget; the heater ranks first by consumed energy.

| Measurement | Result | Report field |
| --- | --- | --- |
| Whether core consumption exceeds the target | `true` | `budget_exceeded` |
| Total estimated consumption | `1.05` | `engineering_analysis.total_kwh` |
| Devices ordered by energy when over target | `["heater", "lamp"]` | `engineering_analysis.reduction_priority` |

`minutes` is the per-reading duration, `samples` lists device names and watts and `budget_kwh` is a demonstration energy target.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `minutes`: integer; `budget_kwh`: integer; `samples`: array (3 items; object).

## Power multiplied by time

The core converts each reading to kWh and aggregates by device. The demand module calculates peak and mean sampled power, sorts devices by energy consumption and reports positive budget excess with a reduction-priority list.

Peak watts is a sampled rate, whereas kWh integrates each assumed interval. Ranking by energy rather than peak alone preserves the role of duration when comparing devices.

### Sampled consumption and budget comparison

Energy integration groups watt readings by device, derives kWh and compares aggregate consumption with the configured demonstration allowance.

```mermaid
flowchart LR
    A["Device watts and sample minutes"] --> B{"Positive interval and nonnegative watt values?"}
    B -->|No| X["Reject invalid measurement"]
    B -->|Yes| C["Group readings by device"]
    C --> D["Sum watts times minutes / 60000"]
    C --> E["Calculate peak and mean watts"]
    D --> F["Total device energy"]
    E --> F
    F --> G["Sum across devices"]
    G --> H{"Total exceeds budget?"}
    H -->|Yes| I["Calculate positive excess and rank devices"]
    H -->|No| J["Zero excess and empty priority list"]
    I --> K["Consumption report"]
    J --> K
```

## Interpretation limits

No electricity billing, real meter calibration or actual demand control is implemented.

Further work: Add variable timestamps, metering device adapters and validation of missing samples.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/energy-monitor.git
cd energy-monitor
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`metering_model.py`](metering_model.py) | Integrate watt readings into kWh | `consumption` |
| [`energy_report.py`](energy_report.py) | Consumption budget report (scenario orchestration) | `base_run`, `run` |
| [`demand_scheduler.py`](demand_scheduler.py) | Rank energy and peak demand | `analyze` |

## Follow-up experiment

Double a sample duration or add another device reading and check which consumption estimates and rankings change.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_demand_scheduler.py`](test_demand_scheduler.py) checks the sample invariants, including:

```python
self.assertEqual(report['budget_excess_kwh'], 0.05)
self.assertEqual(report['reduction_priority'][0], 'heater')
```

Core checks: Known device totals and empty dataset.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_metering_model.py
python test_energy_report.py
python test_server.py
python test_demand_scheduler.py
python test_client.py
python test_batch_runner.py
```
