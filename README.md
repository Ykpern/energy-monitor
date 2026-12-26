# Energy Consumption Monitor

[![Tests](https://github.com/Ykpern/energy-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/energy-monitor/actions/workflows/tests.yml)

Converting device power measurements into energy provides a simple way to inspect consumption and a configured allowance. The model treats watts and sampling time as explicit units.

## How it works

The core converts each reading to kWh and aggregates by device. The demand module calculates peak and mean sampled power, sorts devices by energy consumption and reports positive budget excess with a reduction-priority list.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/energy-monitor.git
cd energy-monitor
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`minutes` is the per-reading duration, `samples` lists device names and watts and `budget_kwh` is a demonstration energy target.

| Field | Shape in the fixture |
| --- | --- |
| `minutes` | integer |
| `budget_kwh` | integer |
| `samples` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "minutes": 30,
  "budget_kwh": 1,
  "samples": [
    {
      "device": "heater",
      "watts": 1000
    },
    {
      "device": "heater",
      "watts": 1000
    },
    {
      "device": "lamp",
      "watts": 100
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `budget_exceeded` | Whether core consumption exceeds the target | `true` |
| `engineering_analysis.total_kwh` | Total estimated consumption | `1.05` |
| `engineering_analysis.reduction_priority` | Devices ordered by energy when over target | `["heater", "lamp"]` |

The `engineering_analysis` section comes from `demand_scheduler.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Double a sample duration or add another device reading and check which consumption estimates and rankings change.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`metering_model.py`](metering_model.py) | Integrate watt readings into kWh. |
| [`energy_report.py`](energy_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`demand_scheduler.py`](demand_scheduler.py) | Rank energy and peak demand. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Known device totals and empty dataset.

The scenario and `demand_scheduler.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_demand_scheduler.py`](test_demand_scheduler.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['budget_excess_kwh'], 0.05)
self.assertEqual(report['reduction_priority'][0], 'heater')
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_metering_model.py
python test_energy_report.py
python test_server.py
python test_demand_scheduler.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No electricity billing, real meter calibration or actual demand control is implemented.

A natural next step would be to add variable timestamps, metering device adapters and validation of missing samples.
