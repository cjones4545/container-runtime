# Lab 11 - Mount Propagation

## Goal
Experiment with the idea that mounts can propagate their visibility across a container boundary in different ways.

## Command
From the repo root:

```bash
python3 pyrun/main.py run \
  --mount-propagation private \
  /bin/echo mount-propagation-ok
```

## What This Demonstrates
- The runtime can accept a mount propagation mode as an option
- The child process can be launched after the host mount tree is adjusted
- The feature mirrors the mount propagation concepts used by real container runtimes

## How This Relates to runc
In a real container runtime such as runc, mount propagation controls how mounts created in one namespace are visible to other namespaces. This matters for bind mounts, shared volumes, and host/container filesystem visibility.

## Similarity to runc
This implementation is simplified, but it follows the same core idea:
- the runtime receives a propagation policy
- it asks the kernel to adjust the mount tree behavior
- the child process runs in an environment shaped by that policy

## Local Container Test Without the Code
If you want to see the principal concept in Docker, try:

```bash
docker run --rm --mount type=bind,source="$(pwd)",target=/data alpine sh -c 'echo hello'
```

The important idea is that mounts can be made visible or hidden depending on how the mount tree is configured.

## Notes
This lab is intentionally educational and does not attempt to reproduce the full complexity of Linux mount propagation semantics.
