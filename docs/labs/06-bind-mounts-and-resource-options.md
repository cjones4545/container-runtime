# Lab 06 - Bind Mounts and Resource Options

## Goal
Exercise the runtime's basic bind-mount and resource-option support.

## Example Command
From the repo root:

```bash
python3 pyrun/main.py run \
  --bind /tmp/hello:/mounted.txt \
  --cpus 0.25 \
  --memory 64m \
  --rootfs /tmp/container-root \
  /bin/sh -c 'cat /mounted.txt'
```

## What This Demonstrates
- The runtime accepts bind-mount style flags
- The runtime can prepare a file inside a target rootfs path before launching the command
- The runtime records CPU and memory constraints as container metadata

## Notes
This implementation is intentionally simple and educational. It does not yet provide a full mount propagation system or a production-grade cgroup controller.
