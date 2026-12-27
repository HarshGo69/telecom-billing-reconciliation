# Setup

Filled in as each component is configured.

## Data generator
- Run: `python generator/generate.py`
- Output: `data/` (not committed)
- November 2026, 1,000 subscriptions, about 86,000 call records
- Answer key: `data/expected/errors.csv`

## Oracle
- Image: gvenzl/oracle-free:23.9-slim-faststart (Docker)
- Service: localhost:1521/FREEPDB1, user `telecom`
- Password comes from the `ORA_PWD` environment variable
- Start: `docker start oracle-free`
- Load: `python scripts/load_oracle.py`
- Note: the newer 26ai image crashed on startup (segmentation fault) on this machine
