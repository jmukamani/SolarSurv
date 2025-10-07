# SolarSurv

A compact health-surveillance and telemetry daemon for off-grid solar installations. SolarSurv collects sensor telemetry, logs system health, evaluates thresholds, and sends alerts (local/SMS) and telemetry over LoRa. It is written in Python and designed to be lightweight and easily deployable on single-board computers.

## Quick summary
- Purpose: monitor sensors, power state and storage; log data and raise alerts when thresholds are exceeded.
- Components: data acquisition, health monitor, threshold checking & alerts, LoRa communication, persistent data logging.
- Location in repo: primary code is under `src/`.

## Repository layout

- `src/` – main application code
  - `main.py` – application entrypoint
  - `alerts/` – alerting modules
    - `local_alerts.py` – local alert mechanisms
    - `sms_handler.py` – SMS alert sender
    - `threshold_checker.py` – threshold logic
  - `communication/` – comms handlers (e.g. LoRa)
    - `lora_handler.py`
  - `config/` – configuration manager code
    - `config_manager.py`
  - `power/` – power management helpers
    - `power_manager.py`
  - `sensors/` – sensor interfaces and health monitoring
    - `sensor_interface.py`
    - `health_monitor.py`
  - `storage/` – data logging and persistent storage
    - `data_logger.py`
  - `templates/` – UI templates (e.g. `dashboard.html`)

- `logs/` – runtime logs (gzipped rotation visible in the repo)
- `config/` – (runtime configuration files or examples may be stored here)
- `backups/` – archived data/backups

> Note: Some `.pyc` files appear in `__pycache__` directories — these are compiled artifacts and not source.

## Requirements
- Python: This project was developed and tested with Python 3.13 (see compiled files like `*.cpython-313.pyc`). Use Python 3.11+ if 3.13 is not available, but 3.13 is recommended for parity.
- Platform: intended for Linux-based SBCs (Raspberry Pi, similar) but can run on Windows for development. LoRa and SMS features require appropriate hardware and drivers.
- Third-party packages: there is no `requirements.txt` included in the repository. Before deploying, inspect `src/` modules for imports and install any missing packages (example packages that may be required: `pyserial`, `requests`, `paho-mqtt`, vendor-specific LoRa/SMS libraries).

## Setup (Windows PowerShell)
1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. (Optional) If you have a `requirements.txt`, install dependencies:

```powershell
pip install -r requirements.txt
```

3. Edit configuration

Open any configuration or credentials required by `src/config/config_manager.py` or files inside `config/`. The project expects runtime configuration to be made available via the configuration manager.

## Run
From the repository root (where `src/` lives) run:

```powershell
python .\src\main.py
```

If you plan to run the daemon on boot on an embedded Linux device, use systemd (or the platform's startup service manager) to start `python /path/to/SolarSurv/src/main.py` as a service under an appropriate user.

## Logs and data
- Logs are written to the `logs/` directory and may be rotated and compressed (gz).
- `storage/data_logger.py` is responsible for persisting telemetry and should be reviewed if you want to change the storage backend or retention policy.

## Configuration
- `src/config/config_manager.py` centralizes runtime settings. Look there for default paths, alerting toggles, and comms setup.
- If you add secrets (SMS API keys, credentials), keep them out of source control and use environment variables or an external secrets store.

## Alerts and communications
- Alerts: threshold evaluation happens in `src/alerts/threshold_checker.py`. On threshold violation the system routes alerts through `local_alerts.py` and `sms_handler.py`.
- LoRa: `src/communication/lora_handler.py` contains LoRa-specific logic. Hardware drivers and libraries are required to actually transmit.

## Development notes
- Tests: there are no automated tests in the repository. Consider adding a small test suite to validate sensor parsing and threshold logic.
- Linting/Formatting: a consistent style (Black/flake8) is recommended but not enforced in the repo.

## Troubleshooting
- If `main.py` fails to start, run it directly and inspect stderr for missing imports. Install missing packages into the venv.
- If LoRa/SMS modules fail, ensure the device drivers are installed, the correct serial device is configured in `config_manager`, and you have permission to access the device nodes.
- If logs are not being produced, check write permissions on the `logs/` directory.

## Contributing
- Fork, make changes on a branch, and open a pull request with a short description of the change and why it's needed.
- If you add external dependencies, please add or update a `requirements.txt` or `pyproject.toml` and document the change in the README.

## License
No license file is included in the repository. Before redistributing or deploying commercially, add an appropriate `LICENSE` file or consult the project owner.

## Contact / Ownership
If you are the repository owner or maintainer, add maintainer contact information here (email, issue tracker link, etc.).

----

If you'd like, I can:
- examine the code and generate a `requirements.txt` with detected imports,
- add a minimal `start` script or a `systemd` service unit for Linux deployment,
- or expand the README with examples derived from `src/main.py` behavior. Tell me which one and I'll proceed.
