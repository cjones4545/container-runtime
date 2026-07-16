# Lab 10 - Pivot Root and Procfs-Style Setup

## Goal
Experiment with a more container-like root switch by pivoting to a new root filesystem and optionally mounting procfs inside the container view.

## Command
From the repo root:

```bash
python3 pyrun/main.py run \
  --rootfs /tmp/container-root \
  --pivot-root /tmp/oldroot \
  --mount-proc \
  /bin/sh -c 'pwd'
```

## What This Demonstrates
- The runtime can attempt a more realistic root switch than a simple `chroot`
- The child process can see a container-like `/proc` view when procfs is mounted
- The feature mirrors the way runc prepares a container filesystem before exec

## How This Relates to runc
In a real container runtime such as runc, the process is often launched after the root filesystem is prepared and the container view is established. A pivot-root step helps make the new root visible to the process, and procfs is commonly mounted so the process can inspect kernel state in a container-friendly way.

## Similarity to runc
This implementation is a heavily simplified version of the same idea:
- runc prepares the filesystem and mounts essential pseudo-filesystems
- the runtime then execs the target command into that environment
- the process behaves as though it is running inside a container

## Local Container Test Without the Code
If you want to understand the principle in a more familiar tool, try this locally with Docker:

```bash
docker run --rm --privileged alpine sh -c 'ls /proc/self'
```

The important idea is that the process is running with a different view of the filesystem and kernel interfaces than the host.

## Notes
This lab is still educational and simplified. It does not yet implement a full, secure, production-grade pivot-root lifecycle.
