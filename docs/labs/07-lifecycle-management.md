# Lab 07 - Container Lifecycle Management

## Goal
Create, start, and delete a container state entry using the runtime.

## Commands
From the repo root:

```bash
mkdir -p /tmp/pyrun-state

python3 pyrun/main.py create --id demo --state-dir /tmp/pyrun-state
python3 pyrun/main.py start --id demo --state-dir /tmp/pyrun-state
python3 pyrun/main.py delete --id demo --state-dir /tmp/pyrun-state
```

## What This Demonstrates
- The runtime can manage a container lifecycle in a simple state-based way
- State is stored as JSON files on disk
- The runtime now has a lightweight notion of container creation and teardown

## Notes
This is a minimal educational lifecycle model. It is not yet a full OCI runtime lifecycle engine.
