# Lab 05 - Working Directory and Root Filesystem

## Goal
Set the process working directory and optionally switch into a root filesystem directory before launching the command.

## Commands
From the repo root:

```bash
python3 pyrun/main.py run --workdir /tmp /bin/pwd
```

And, for a rootfs-style switch:

```bash
python3 pyrun/main.py run --rootfs /tmp /bin/pwd
```

## What This Demonstrates
- The runtime can change the child process working directory
- The runtime can also try to switch into a chosen root filesystem path
- This is an early approximation of the filesystem context that containers provide

## Notes
A real `chroot` requires privileges. In this container, the runtime may fall back to a directory change when `chroot` is not permitted.
