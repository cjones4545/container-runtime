# Lab 04 - PID Namespace

## Goal
Run a command so that it appears as PID 1 inside a new PID namespace.

## Command
From the repo root:

```bash
python3 pyrun/main.py run /bin/sh -c 'echo $$'
```

## Expected Result
The output should be:

```text
1
```

## What This Demonstrates
- The runtime creates a child process
- The child tries to enter a new PID namespace using `CLONE_NEWPID`
- The target process is then launched inside that isolated namespace

## Notes
In this environment, namespace creation may require elevated privileges, so the runtime may fall back to `sudo unshare` when needed.
