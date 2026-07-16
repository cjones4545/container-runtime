# Lab 12 - Mount Namespace

## Goal
Experiment with the idea that a process can be given its own private mount view through a new mount namespace.

## Command
From the repo root:

```bash
python3 pyrun/main.py run --mountns /bin/echo mount-ns-ok
```

## What This Demonstrates
- The runtime can request a new mount namespace for the child process
- The child process runs with a different mount-view context from the host
- The feature mirrors the mount-isolation concept used by real container runtimes

## How This Relates to runc
In runc and other container runtimes, mount namespaces are a key part of isolating the container filesystem view from the host. This is one of the foundational steps that makes a container feel like it has its own private filesystem layout.

## Similarity to runc
This implementation is intentionally simplified, but it follows the same core concept:
- the runtime asks the kernel for a new mount namespace
- the child process runs inside that namespace
- the mount view is now isolated from the parent context

## Local Container Test Without the Code
If you want to see the principle in a real container tool, try:

```bash
docker run --rm alpine sh -c 'mount | head'
```

The important idea is that the container process sees a different mount view from the host process.

## Notes
This lab is educational and does not attempt to reproduce the full complexity of realistic mount namespace semantics.
