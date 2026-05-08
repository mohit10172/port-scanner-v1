# Interview-Ready Port Scanner (Python)

This project scans TCP ports on a target host using concurrent workers and reports open ports with optional banner grabbing.

## Why this project matters in interviews

- Demonstrates practical networking with sockets (TCP connect scans).
- Shows controlled concurrency using a thread pool.
- Uses defensive input validation and clean CLI ergonomics.
- Produces machine-readable output for automation (`--json-output`).

## Features

- Configurable target host (`IP` or hostname)
- Configurable port range (`--ports START-END`)
- Configurable timeout and concurrency (`--timeout`, `--workers`)
- Optional banner grabbing (`--banner`)
- Optional JSON report output (`--json-output`)

## Project Structure

- `scanner.py`: main scanner implementation + CLI
- `test_scanner.py`: unit tests for core utility behavior

## Run the scanner

From this directory:

```bash
python3 scanner.py 127.0.0.1
```

Scan custom ports with tuned concurrency:

```bash
python3 scanner.py scanme.nmap.org --ports 1-1024 --workers 150 --timeout 0.8
```

Enable banner grabbing and save JSON:

```bash
python3 scanner.py 127.0.0.1 --ports 20-2000 --banner --json-output report.json
```

## Run tests

```bash
python3 -m unittest -v
```

## Example interview explanation

"This scanner performs a TCP connect scan by attempting socket connections across a port range using a thread pool for speed. It validates all user inputs, resolves likely services for open ports, optionally captures banners for additional fingerprinting, and can export results as JSON for downstream automation."

## Ethical and legal usage

Only scan systems you own or are explicitly authorized to test. Unauthorized scanning may violate policy or law.
