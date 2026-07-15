import os
import subprocess
import sys


def usage() -> None:
    print("Usage: python3 main.py [run] <command> [args...]")
    print("Example: python3 main.py /bin/echo hello")
    print("Example: python3 main.py run /bin/echo hello")
    print("Example: python3 main.py run --workdir /tmp /bin/pwd")
    print("Example: python3 main.py run --rootfs /tmp /bin/pwd")
    sys.exit(1)


def parse_args(argv: list[str]) -> tuple[str, list[str], str | None, str | None]:
    if len(argv) < 2:
        usage()

    args = argv[2:] if argv[1] == "run" else argv[1:]
    workdir = None
    rootfs = None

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
        else:
            usage()

    if not args:
        usage()

    return args[0], args[1:], workdir, rootfs


def spawn_child(command: str, command_args: list[str], workdir: str | None, rootfs: str | None) -> int:
    pid = os.fork()
    if pid == 0:
        if rootfs is not None:
            try:
                os.chroot(rootfs)
                os.chdir("/")
            except PermissionError:
                os.chdir(rootfs)
        elif workdir is not None:
            os.chdir(workdir)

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


def main() -> None:
    command, command_args, workdir, rootfs = parse_args(sys.argv)
    sys.exit(spawn_child(command, command_args, workdir, rootfs))


if __name__ == "__main__":
    main()
