# ScannerPort

ScannerPort is a Python desktop GUI port scanner for authorized network discovery. It accepts a domain, IP address, or full URL, scans selected ports, shows live results, and exports reports.

## Features

- Domain, IP, and URL input normalization
- Scan presets: Common, Web, Remote, Database, Mail
- Custom port range and port list input, for example `22,80,443,8000-8010`
- Timeout modes: Fast, Normal, Deep
- Threaded scanning with progress bar and stop control
- Open-only filter, search, and sortable results table
- Banner preview for open ports
- Risk labels and defensive recommendations
- CSV, JSON, and HTML report export
- Local scan history viewer
- Preflight checker for lint, type check, tests, compile, line limit, and optional duplication scan

## Safety Notice

Only scan systems you own or have explicit permission to test. This project is for learning, defensive checks, and authorized administration.

## Requirements

- Python 3.11+
- Windows, macOS, or Linux
- Flet, installed from `requirements.txt`

Install dependencies:

```powershell
py -m pip install -r requirements.txt
```

## Run

```powershell
py app.py
```

`app.py` launches the Flet UI. `flet_app.py` contains the app implementation.

## Preflight Checks

Run before submitting or testing manually:

```powershell
py check.py
```

Optional duplicate-code scan:

```powershell
py check.py --jscpd
```

The checker runs:

- per-file line limit, max `250` lines
- `ruff`
- `ty`
- unit tests
- Python compile check
- optional `jscpd`

## Project Structure

```text
app.py                 Flet GUI launcher
check.py               preflight validation script
flet_app.py            compatibility launcher
scanner.py             compatibility exports
scannerport_flet/
  app.py               Flet GUI implementation
  controls.py          reusable Flet controls
  state.py             UI state helpers
  theme.py             visual tokens
scannerport/
  core.py              socket scanning logic
  history.py           local scan history
  ports.py             presets and port parsing
  reports.py           CSV, JSON, HTML reports
  risk.py              defensive risk labels
  summary.py           filtering, sorting, searching, summary
  targets.py           target normalization and DNS resolve
tests/
  test_scanner.py      unit tests
```

## Example Inputs

```text
localhost
127.0.0.1
scanme.nmap.org
https://www.example.com/
```

## Notes

- Use `localhost` or `127.0.0.1` for safe demos.
- Public websites can block, rate-limit, or return few visible results.
- Banner grabbing is best-effort and may be empty for many services.
