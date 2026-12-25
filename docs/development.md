# Development
```
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
python -m pytest -q            # or: python -m unittest discover -s tests
python scripts/benchmark.py
python scripts/check_no_network.py
```
Core logic (`gestly/core`) has no UI/OS/camera dependencies and is
fully unit-tested with synthetic landmarks and mock adapters. Keep
Windows and macOS code in their adapter modules only. Never log frames
or landmark streams.
