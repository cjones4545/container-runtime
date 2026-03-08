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

The runtime currently supports the following core container primitives.

## PID Namespace

A new PID namespace is created so the container process becomes **PID 1** inside its own environment.

Example:

```text
unshare -p -f
```

Inside the container:

```text
echo $$
```

Returns:

```text
1
```

This mirrors how container processes appear isolated from host processes.

## Mount Namespace

A new mount namespace ensures filesystem mounts created inside the container do not propagate back to the host system.

```text
unshare -m
```

This allows the runtime to construct a custom filesystem environment for the container process.

## Root Filesystem Isolation

The runtime uses an Alpine Linux root filesystem and switches the visible root directory using `chroot`.

```text
chroot /rootfs/alpine
```

This allows the container process to see its own filesystem layout independent of the host.

## Proper Mount Setup

To create a functional container environment, several pseudo-filesystems must be mounted inside the container root.

The runtime performs the following mounts:

```text
mount -t proc proc /proc
mount -t sysfs sys /sys
mount -t tmpfs tmpfs /dev
```

These mounts allow standard Linux tools to function correctly inside the container.

Examples:

- `ps`
- `df`
- `mount`
- process inspection

## Root Filesystem Mount Fix

One important discovery during development was that simply using `chroot` is not sufficient.

If the root filesystem is not a mountpoint, commands like `df` fail because the kernel mount table does not contain an entry for `/`.

To solve this, the runtime performs a **bind mount of the rootfs onto itself**:

```text
mount --bind ROOTFS ROOTFS
```

This ensures the root filesystem appears as a proper mount inside the mount namespace.

This mirrors behavior used by real container runtimes.

---

# Example Usage

Run a command inside the runtime:

```bash
python3 pyrun/main.py "echo PID=\$\$; cat /etc/os-release"
```

Example output:

```text
PID=1
NAME="Alpine Linux"
VERSION_ID=3.x.x
```

Start an interactive shell inside the container:

```bash
python3 pyrun/main.py /bin/sh
```

---

# Root Filesystem Setup

This project uses the **Alpine Linux minirootfs** as the container filesystem.

Example setup:

```bash
mkdir -p /rootfs/alpine
cd /rootfs/alpine

curl -LO https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/x86_64/alpine-minirootfs-*.tar.gz

tar -xzf alpine-minirootfs-*.tar.gz
```

The extracted root filesystem is intentionally **not committed to the repository**.

---

# Project Structure

```text
Toy-container-runtime/
│
├── docs/
│   └── labs/
│       ├── 03-rootfs-chroot.md
│       └── 04-volume-bind-mount.md
│
├── pyrun/
│   └── main.py
│
└── README.md
```

## Structure Notes

- `README.md` documents the project at a high level.
- `pyrun/main.py` contains the current runtime implementation.
- `docs/labs/` contains step-by-step notes for each feature added during development.

---

# Planned Features

Future iterations of this runtime will experiment with additional container primitives including:

- Bind mounts (container volumes)
- cgroups v2 resource limits
- CPU and memory isolation
- network namespaces
- veth pair networking
- bridge networking and NAT
- container lifecycle management
- `pivot_root` vs `chroot`
- potentially rewriting the runtime in Go

These features will gradually bring the runtime closer to what tools like **runc** perform internally.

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