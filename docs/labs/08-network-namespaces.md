# Lab 08 - Network Namespaces

## Goal
Create a new network namespace and run a command inside it.

## Command
From the repo root:

```bash
python3 pyrun/main.py run --netns /bin/sh -c 'ip addr show lo'
```

## What This Demonstrates
- The runtime can request a new network namespace with `CLONE_NEWNET`
- The target process runs inside the isolated network context
- This is the foundation for container networking

## Notes
This is an educational milestone. It does not yet provide host-to-container networking or full bridge/NAT support.
