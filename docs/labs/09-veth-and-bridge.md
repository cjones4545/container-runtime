# Lab 09 - Veth Pairs and Bridge-Style Networking

## Goal
Experiment with a simple veth-pair style link and bridge-like setup inside the runtime.

## Command
From the repo root:

```bash
python3 pyrun/main.py run --netns --veth br0 /bin/sh -c 'ip addr show'
```

## What This Demonstrates
- The runtime can try to create a veth pair
- A simple bridge-like interface is referenced from the CLI
- The child process is launched inside a network namespace context

## Notes
This is still a minimal educational implementation. It does not yet provide full host connectivity, NAT, or robust bridge behavior.
