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

## 8. Veth/bridge-style networking experiment

A minimal veth-style command path is also available for exploration.

```bash
python3 pyrun/main.py run --netns --veth br0 /bin/sh -c 'ip addr show'
```

## 9. Pivot-root and procfs-style setup

The runtime can try a more container-like root switch using a pivot-root flow and optionally mount a proc filesystem inside the new root.

```bash
python3 pyrun/main.py run --rootfs /tmp/container-root --pivot-root /tmp/oldroot --mount-proc /bin/sh -c 'pwd'
```

## 10. Mount propagation policy

The runtime can also accept a simple mount propagation mode to demonstrate that mounts can be configured to propagate differently across namespaces.

```bash
python3 pyrun/main.py run --mount-propagation private /bin/echo mount-propagation-ok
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

# How Each Feature Maps to runc

The runtime is intentionally tiny, but each feature mirrors an idea that runc relies on when launching a container.

- CLI and process execution: runc starts a target process from a prepared filesystem and command line.
  - Local test: run `docker run --rm alpine /bin/echo hello` and compare it with `python3 pyrun/main.py /bin/echo hello`.
- PID namespaces: runc requests a new PID namespace so the child appears as PID 1 inside the container.
  - Local test: `docker run --rm alpine sh -c 'echo $$'`.
- Working directory and rootfs selection: runc prepares the execution context before exec.
  - Local test: `docker run --rm -w /tmp alpine pwd` and `docker run --rm alpine sh -c 'pwd'`.
- Bind mounts and resource options: runc uses mount and cgroup hooks to expose files and enforce limits.
  - Local test: `docker run --rm -v "$PWD:/data" alpine sh -c 'cat /data/README.md'`.
- Lifecycle management: runc tracks container state transitions, even if the full state machine is much more complex in practice.
  - Local test: `docker create --name demo alpine true` followed by `docker start demo` and `docker rm demo`.
- Network namespaces: runc places the process in a private networking context.
  - Local test: `docker run --rm alpine sh -c 'ip addr show lo'`.
- Veth/bridge-style networking: runc can be paired with bridge networking via the host network stack.
  - Local test: `docker run --rm alpine sh -c 'ip addr show'` inside a networked container.
- Pivot-root and procfs setup: runc switches the root filesystem and mounts kernel pseudo-filesystems such as `/proc` for a more container-like view.
  - Local test: `docker run --rm --privileged alpine sh -c 'ls /proc/self'` and compare the effect with the runtime’s `--pivot-root --mount-proc` flag.
- Mount propagation: runc uses mount propagation rules to decide whether mounts created in one namespace are visible in another.
  - Local test: `docker run --rm --mount type=bind,source="$(pwd)",target=/data alpine sh -c 'echo hello'` to see how mounts are surfaced into the container environment.

# Next Milestones

The next natural steps for the project are:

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