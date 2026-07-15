# Lab 03 - CLI and Process Execution

## Goal
Run a command directly from the Python runtime instead of relying on a shell wrapper.

## Command
From the repo root:

```bash
python3 pyrun/main.py /bin/echo hello
```

You can also use the explicit subcommand form:

```bash
python3 pyrun/main.py run /bin/echo hello
```

## What This Demonstrates
- The runtime parses a command from the CLI
- It launches the target process with `execvp`
- The program now owns the process launch path instead of just calling `unshare` indirectly

## Why This Matters
This is the first step toward a mini-runc style runtime because it moves from "shelling out" to "owning the child process lifecycle".
