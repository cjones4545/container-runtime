# Toy-container-runtime — Minimal Container Runtime Experiment

This repository contains an experimental container runtime built from scratch in a home lab environment. The goal of this project is to better understand how containerization works at the lowest level by interacting directly with Linux kernel primitives such as namespaces, filesystem isolation, and mount manipulation.

Rather than relying on tools like Docker or Kubernetes, this project incrementally recreates the core mechanisms used by modern container runtimes such as **runc**.

This project is intentionally educational and focuses on learning how containers work internally.

---

# Why This Project Exists

Most engineers interact with containers through high-level tools like Docker, Kubernetes, or container platforms without ever seeing how containers are actually created by the operating system.

Under the hood, containers are not virtual machines. They are simply **Linux processes running with isolation mechanisms provided by the kernel**.

This project explores those mechanisms directly in order to understand:

- How Linux namespaces isolate processes
- How mount namespaces isolate filesystems
- How root filesystems are constructed
- How container runtimes prepare an execution environment
- How container platforms ultimately communicate with the Linux kernel

Understanding these fundamentals makes it much easier to reason about container behavior, debugging, and security.

---

# Where This Fits in the Container Stack

Modern container platforms are built in layers.

```text
Docker CLI
     ↓
Docker Daemon
     ↓
containerd
     ↓
runc (OCI runtime)
     ↓
Linux Kernel
```

This project focuses on the **runtime layer**, which is responsible for taking a prepared filesystem and launching a process with the correct Linux isolation primitives applied.

Tools like Docker and Kubernetes operate at much higher abstraction levels.

---

# Current Features Implemented

The runtime now has a small but growing set of container-like features. These are intentionally educational and simplified, but they cover the core ideas behind how a real runtime prepares and launches a process.

## 1. CLI and process execution

The runtime can launch a command directly from Python instead of relying on a shell wrapper.

```bash
python3 pyrun/main.py /bin/echo hello
```

It also supports an explicit `run` form:

```bash
python3 pyrun/main.py run /bin/echo hello
```

## 2. PID namespace support

The child process can try to enter a new PID namespace so it appears as PID 1 inside its own environment.

```bash
python3 pyrun/main.py run /bin/sh -c 'echo $$'
```

Expected output:

```text
1
```

## 3. Working directory and rootfs-style switching

The runtime can change the working directory before execing the target command, and it can also try to switch into a chosen root filesystem path.

```bash
python3 pyrun/main.py run --workdir /tmp /bin/pwd
python3 pyrun/main.py run --rootfs /tmp /bin/pwd
```

## 4. Bind mounts and resource options

The runtime accepts simple bind-mount and resource-related flags for experimentation.

```bash
python3 pyrun/main.py run \
  --bind /tmp/hello:/mounted.txt \
  --cpus 0.25 \
  --memory 64m \
  --rootfs /tmp/container-root \
  /bin/sh -c 'cat /mounted.txt'
```

## 5. Lightweight lifecycle management

The runtime now has a tiny state-based lifecycle interface for creating, starting, and deleting container state entries.

```bash
mkdir -p /tmp/pyrun-state
python3 pyrun/main.py create --id demo --state-dir /tmp/pyrun-state
python3 pyrun/main.py start --id demo --state-dir /tmp/pyrun-state
python3 pyrun/main.py delete --id demo --state-dir /tmp/pyrun-state
```

## 6. Network namespaces

The runtime can request a new network namespace for the child process.

```bash
python3 pyrun/main.py run --netns /bin/sh -c 'ip addr show lo'
```

## 7. Veth/bridge-style networking experiment

A minimal veth-style command path is also available for exploration.

```bash
python3 pyrun/main.py run --netns --veth br0 /bin/sh -c 'ip addr show'
```

These features are intentionally simple and educational. They are not a secure or production-grade container runtime.

---

# Example Usage

Run a command inside the runtime:

```bash
python3 pyrun/main.py /bin/echo hello
```

Start an interactive shell inside the child process:

```bash
python3 pyrun/main.py run /bin/sh
```

---

# Project Structure

```text
Toy-container-runtime/
│
├── docs/
│   └── labs/
│       ├── 02-mount-namespace.md
│       ├── 03-run-command.md
│       ├── 04-pid-namespace.md
│       ├── 05-working-directory-and-rootfs.md
│       ├── 06-bind-mounts-and-resource-options.md
│       ├── 07-lifecycle-management.md
│       ├── 08-network-namespaces.md
│       └── 09-veth-and-bridge.md
│
├── pyrun/
│   └── main.py
├── tests/
│   └── test_main.py
└── README.md
```

## Structure Notes

- `README.md` documents the project at a high level.
- `pyrun/main.py` contains the current runtime implementation.
- `docs/labs/` contains step-by-step notes for each feature added during development.
- `tests/test_main.py` exercises the runtime through real subprocess-based CLI tests.

---

# Next Milestones

The next natural steps for the project are:

- add a more realistic `pivot_root` flow
- improve bind-mount behavior to use real mount semantics
- enforce cgroup limits more directly at the kernel level
- build a more realistic bridge/NAT networking path
- potentially rewrite the runtime in Go for a more production-like structure

---

# Important Disclaimer

This project is **not a secure container runtime** and should not be used to run untrusted workloads.

Production container runtimes implement additional security features including:

- user namespaces
- seccomp filtering
- capability dropping
- strict mount propagation rules
- full cgroup lifecycle management

This project exists purely for educational purposes.

---

# Author

Built as a personal learning project while exploring container runtime internals in a home lab environment.