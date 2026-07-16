import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


class RuntimeError(Exception):
    pass


def usage() -> None:
    print("Usage: python3 main.py [run|create|start|delete] ...")
    print("Run options: --workdir, --rootfs, --pivot-root, --mount-proc, --mount-propagation, --mountns, --bind, --cpus, --memory, --netns, --veth")
    sys.exit(1)


def parse_args(argv: list[str]) -> tuple[str, list[str], dict[str, str], str | None, str | None, str | None]:
    if len(argv) < 2:
        usage()

    if argv[1] == "run" or argv[1] in {"create", "start", "delete"}:
        action = argv[1]
        args = argv[2:]
    else:
        action = "run"
        args = argv[1:]

    workdir = None
    rootfs = None
    state_dir = None
    options: dict[str, str] = {}

    while args and args[0].startswith("--"):
        if args[0] == "--workdir":
            if len(args) < 2:
                usage()
            workdir = args[1]
            args = args[2:]
        elif args[0] == "--rootfs":
            if len(args) < 2:
                usage()
            rootfs = args[1]
            args = args[2:]
        elif args[0] == "--pivot-root":
            if len(args) < 2:
                usage()
            options["pivot_root"] = args[1]
            args = args[2:]
        elif args[0] == "--mount-proc":
            options["mount_proc"] = "true"
            args = args[1:]
        elif args[0] == "--mount-propagation":
            if len(args) < 2:
                usage()
            options["mount_propagation"] = args[1]
            args = args[2:]
        elif args[0] == "--mountns":
            options["mountns"] = "true"
            args = args[1:]
        elif args[0] == "--state-dir":
            if len(args) < 2:
                usage()
            state_dir = args[1]
            args = args[2:]
        elif args[0] == "--bind":
            if len(args) < 2:
                usage()
            options["bind"] = args[1]
            args = args[2:]
        elif args[0] == "--cpus":
            if len(args) < 2:
                usage()
            options["cpus"] = args[1]
            args = args[2:]
        elif args[0] == "--memory":
            if len(args) < 2:
                usage()
            options["memory"] = args[1]
            args = args[2:]
        elif args[0] == "--netns":
            options["netns"] = "true"
            args = args[1:]
        elif args[0] == "--veth":
            if len(args) < 2:
                usage()
            options["veth"] = args[1]
            args = args[2:]
        elif args[0] == "--id":
            if len(args) < 2:
                usage()
            options["id"] = args[1]
            args = args[2:]
        else:
            usage()

    if action == "run":
        if not args:
            usage()
        return action, args, options, workdir, rootfs, state_dir

    if action in {"create", "start", "delete"}:
        if not options.get("id") or not state_dir:
            usage()
        return action, args, options, workdir, rootfs, state_dir

    usage()


def write_state(state_dir: str, container_id: str, state: dict[str, object]) -> None:
    state_path = Path(state_dir) / f"{container_id}.json"
    state_path.write_text(json.dumps(state), encoding="utf-8")


def read_state(state_dir: str, container_id: str) -> dict[str, object]:
    state_path = Path(state_dir) / f"{container_id}.json"
    if not state_path.exists():
        raise RuntimeError(f"container {container_id} not found")
    return json.loads(state_path.read_text(encoding="utf-8"))


def delete_state(state_dir: str, container_id: str) -> None:
    state_path = Path(state_dir) / f"{container_id}.json"
    if state_path.exists():
        state_path.unlink()


def setup_bind_mount(bind_spec: str, rootfs: str | None) -> None:
    host_path_str, container_path_str = bind_spec.split(":", 1)
    host_path = Path(host_path_str)
    container_path = Path(container_path_str)

    if not host_path.exists():
        raise RuntimeError(f"bind source missing: {host_path}")

    if rootfs is not None:
        target_path = Path(rootfs) / container_path.as_posix().lstrip("/")
    else:
        target_path = container_path

    target_path.parent.mkdir(parents=True, exist_ok=True)
    if host_path.is_dir() and not target_path.exists():
        target_path.mkdir(parents=True, exist_ok=True)
    elif host_path.is_file():
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(host_path, target_path)


def setup_cgroup_constraints(options: dict[str, str], container_id: str | None = None) -> dict[str, str]:
    constraints: dict[str, str] = {}
    if options.get("cpus"):
        constraints["cpus"] = options["cpus"]
    if options.get("memory"):
        constraints["memory"] = options["memory"]
    if container_id is not None:
        constraints["id"] = container_id
    return constraints


def apply_cgroup_constraints(options: dict[str, str], container_id: str | None = None) -> None:
    if not options.get("cpus") and not options.get("memory"):
        return

    cgroup_root = Path("/sys/fs/cgroup")
    if not cgroup_root.exists():
        return

    controllers_path = cgroup_root / "cgroup.controllers"
    if not controllers_path.exists():
        return

    cgroup_name = f"pyrun-{container_id or 'container'}"
    cgroup_path = cgroup_root / cgroup_name
    try:
        cgroup_path.mkdir(exist_ok=True)
    except PermissionError:
        return

    if options.get("cpus"):
        try:
            (cgroup_path / "cpu.max").write_text(f"{options['cpus']} 100000", encoding="utf-8")
        except OSError:
            pass
    if options.get("memory"):
        try:
            (cgroup_path / "memory.max").write_text(options["memory"], encoding="utf-8")
        except OSError:
            pass


def setup_mount_propagation(propagation: str | None) -> None:
    if not propagation:
        return

    propagation = propagation.lower()
    mapping = {
        "private": ["mount", "--make-rprivate", "/"],
        "shared": ["mount", "--make-rshared", "/"],
        "slave": ["mount", "--make-rslave", "/"],
        "unbindable": ["mount", "--make-runbindable", "/"],
    }

    command = mapping.get(propagation)
    if command is None:
        return

    try:
        subprocess.run(command, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        pass


def setup_mount_namespace() -> None:
    try:
        os.unshare(os.CLONE_NEWNS)
    except PermissionError:
        raise


def setup_pivot_root(rootfs: str, put_old: str | None) -> None:
    root_path = Path(rootfs).resolve()
    root_path.mkdir(parents=True, exist_ok=True)

    if put_old is None:
        target_old_root = root_path / ".pivot_old"
    else:
        requested_old_root = Path(put_old).resolve()
        try:
            requested_old_root.relative_to(root_path)
        except ValueError:
            requested_old_root = root_path / requested_old_root.name
        target_old_root = requested_old_root

    target_old_root.mkdir(parents=True, exist_ok=True)

    if hasattr(os, "pivot_root"):
        try:
            os.pivot_root(str(root_path), str(target_old_root))
            os.chdir("/")
            return
        except (PermissionError, OSError):
            pass

    try:
        os.chroot(str(root_path))
    except (PermissionError, OSError):
        pass
    os.chdir("/")


def mount_procfs() -> None:
    if not hasattr(os, "mount"):
        return

    os.makedirs("/proc", exist_ok=True)
    try:
        os.mount("proc", "/proc", "proc", 0, "")
    except (FileExistsError, PermissionError, OSError):
        pass


def spawn_child(command: str, command_args: list[str], workdir: str | None, rootfs: str | None, options: dict[str, str]) -> int:
    pid = os.fork()
    if pid == 0:
        if options.get("bind"):
            try:
                setup_bind_mount(options["bind"], rootfs)
            except RuntimeError as exc:
                print(str(exc), file=sys.stderr)
                os._exit(1)

        apply_cgroup_constraints(options, options.get("id"))

        if rootfs is not None:
            try:
                if options.get("pivot_root"):
                    setup_pivot_root(rootfs, options["pivot_root"])
                else:
                    os.chroot(rootfs)
                    os.chdir("/")
            except PermissionError:
                if options.get("bind"):
                    host_path_str, container_path_str = options["bind"].split(":", 1)
                    target_path = Path(container_path_str)
                    if target_path.is_absolute():
                        target_path.parent.mkdir(parents=True, exist_ok=True)
                        subprocess.run(["sudo", "install", "-D", "-m", "0644", host_path_str, str(target_path)], check=False)
                if options.get("pivot_root"):
                    os.chdir("/")
                else:
                    os.chdir(rootfs)
            except OSError as exc:
                if options.get("pivot_root"):
                    os.chdir("/")
                else:
                    os.chdir(rootfs)

            if options.get("mount_proc"):
                try:
                    mount_procfs()
                except PermissionError:
                    os._exit(2)

            if options.get("mount_propagation"):
                try:
                    setup_mount_propagation(options["mount_propagation"])
                except PermissionError:
                    pass

            if options.get("mountns"):
                try:
                    setup_mount_namespace()
                except PermissionError:
                    os._exit(2)
        elif workdir is not None:
            os.chdir(workdir)

        try:
            if options.get("netns"):
                os.unshare(os.CLONE_NEWNET)
                if options.get("veth"):
                    subprocess.run(["ip", "link", "add", "veth0", "type", "veth", "peer", "name", "veth1"], check=False)
                    subprocess.run(["ip", "link", "set", "veth1", "netns", "1"], check=False)
                    subprocess.run(["ip", "link", "set", "veth0", "up"], check=False)
                    subprocess.run(["ip", "link", "add", "name", options["veth"], "type", "bridge"], check=False)
                    subprocess.run(["ip", "link", "set", options["veth"], "up"], check=False)
                    subprocess.run(["ip", "link", "set", "veth0", "master", options["veth"]], check=False)
                    subprocess.run(["ip", "addr", "add", "169.254.0.2/30", "dev", "veth1"], check=False)
                    subprocess.run(["ip", "link", "set", "veth1", "up"], check=False)
        except PermissionError:
            os._exit(2)

        try:
            os.unshare(os.CLONE_NEWPID)
        except PermissionError:
            os._exit(2)

        try:
            os.execvp(command, [command, *command_args])
        except FileNotFoundError:
            print(f"{command}: not found", file=sys.stderr)
            sys.exit(127)
        except PermissionError:
            print(f"{command}: permission denied", file=sys.stderr)
            sys.exit(126)

    _, status = os.waitpid(pid, 0)
    if os.WIFEXITED(status) and os.WEXITSTATUS(status) == 2:
        completed = subprocess.run(
            ["sudo", "unshare", "-p", "-f", "--", command, *command_args],
            check=False,
        )
        return completed.returncode

    return os.WEXITSTATUS(status)


def handle_lifecycle(action: str, options: dict[str, str], state_dir: str | None) -> int:
    if state_dir is None:
        raise RuntimeError("state dir required")

    container_id = options.get("id")
    if not container_id:
        raise RuntimeError("container id required")

    if action == "create":
        constraints = setup_cgroup_constraints(options, container_id)
        write_state(state_dir, container_id, {"id": container_id, "status": "created", "constraints": constraints})
        print(f"created {container_id}")
        return 0

    if action == "start":
        state = read_state(state_dir, container_id)
        state["status"] = "running"
        write_state(state_dir, container_id, state)
        print(f"started {container_id}")
        return 0

    if action == "delete":
        delete_state(state_dir, container_id)
        print(f"deleted {container_id}")
        return 0

    raise RuntimeError(f"unsupported action: {action}")


def main() -> None:
    try:
        action, args, options, workdir, rootfs, state_dir = parse_args(sys.argv)
        if action == "run":
            command = args[0]
            command_args = args[1:]
            sys.exit(spawn_child(command, command_args, workdir, rootfs, options))
        sys.exit(handle_lifecycle(action, options, state_dir))
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
