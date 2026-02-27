# Lab 02 - Mount Namespace (-m) and /proc

## Goal
Run a command in:
- a new PID namespace (so the process tree is isolated)
- a new mount namespace (so mounts do not affect the host)
- with /proc mounted correctly (so tools like `ps` show the right view)

## Command
From the repo root:

```bash
python3 main.py bash