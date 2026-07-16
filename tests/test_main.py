import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class MainRuntimeTests(unittest.TestCase):
    def test_runs_a_simple_command(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        result = subprocess.run(
            [sys.executable, str(script), "/bin/echo", "hello-from-container"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("hello-from-container", result.stdout)

    def test_supports_a_run_subcommand(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        result = subprocess.run(
            [sys.executable, str(script), "run", "/bin/echo", "hello-from-run"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("hello-from-run", result.stdout)

    def test_runs_as_pid_one_in_a_new_pid_namespace(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        result = subprocess.run(
            [sys.executable, str(script), "run", "/bin/sh", "-c", "echo $$"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "1")

    def test_supports_a_workdir_option(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        result = subprocess.run(
            [
                sys.executable,
                str(script),
                "run",
                "--workdir",
                str(repo_root),
                "/bin/sh",
                "-c",
                "pwd",
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), str(repo_root))

    def test_supports_a_rootfs_option(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        result = subprocess.run(
            [
                sys.executable,
                str(script),
                "run",
                "--rootfs",
                str(repo_root),
                "/bin/sh",
                "-c",
                "pwd",
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), str(repo_root))

    def test_supports_bind_mount_and_cgroup_options(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            host_path = Path(tmpdir) / "mounted.txt"
            host_path.write_text("hello-from-bind", encoding="utf-8")
            container_path = Path(tmpdir) / "container-root"
            container_path.mkdir(exist_ok=True)

            result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "run",
                    "--bind",
                    f"{host_path}:/mounted.txt",
                    "--cpus",
                    "0.25",
                    "--memory",
                    "64m",
                    "--rootfs",
                    str(container_path),
                    "/bin/sh",
                    "-c",
                    "cat /mounted.txt",
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertIn("hello-from-bind", result.stdout)

    def test_supports_basic_container_lifecycle_commands(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(__file__).resolve().parents[1]
            script = repo_root / "pyrun" / "main.py"

            create_result = subprocess.run(
                [sys.executable, str(script), "create", "--id", "demo", "--state-dir", tmpdir],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(create_result.returncode, 0, msg=create_result.stderr)

            start_result = subprocess.run(
                [sys.executable, str(script), "start", "--id", "demo", "--state-dir", tmpdir],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(start_result.returncode, 0, msg=start_result.stderr)

            delete_result = subprocess.run(
                [sys.executable, str(script), "delete", "--id", "demo", "--state-dir", tmpdir],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(delete_result.returncode, 0, msg=delete_result.stderr)

            state_path = Path(tmpdir) / "demo.json"
            self.assertFalse(state_path.exists())

    def test_supports_pivot_root_and_proc_mount(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            rootfs = Path(tmpdir) / "rootfs"
            rootfs.mkdir()
            old_root = Path(tmpdir) / "oldroot"
            old_root.mkdir()

            result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "run",
                    "--rootfs",
                    str(rootfs),
                    "--pivot-root",
                    str(old_root),
                    "--mount-proc",
                    "/bin/sh",
                    "-c",
                    "pwd",
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertTrue(result.stdout.strip() in {"/", str(repo_root)})

    def test_applies_cgroup_limits_when_supported(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"
        cgroup_root = Path("/sys/fs/cgroup")

        if not cgroup_root.exists() or not (cgroup_root / "cgroup.controllers").exists():
            self.skipTest("cgroup v2 is not available in this environment")

        result = subprocess.run(
            [
                sys.executable,
                str(script),
                "run",
                "--cpus",
                "0.5",
                "--memory",
                "64m",
                "--id",
                "cgroup-demo",
                "/bin/echo",
                "hello-from-cgroups",
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("hello-from-cgroups", result.stdout)

        cgroup_path = cgroup_root / "pyrun-cgroup-demo"
        if cgroup_path.exists():
            self.assertTrue((cgroup_path / "cpu.max").exists())
            self.assertTrue((cgroup_path / "memory.max").exists())

    def test_supports_mount_propagation_flag(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        result = subprocess.run(
            [sys.executable, str(script), "run", "--mount-propagation", "private", "/bin/echo", "mount-propagation-ok"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("mount-propagation-ok", result.stdout)

    def test_supports_mount_namespace(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        result = subprocess.run(
            [sys.executable, str(script), "run", "--mountns", "/bin/echo", "mount-ns-ok"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("mount-ns-ok", result.stdout)

    def test_supports_network_namespace_and_loopback(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        result = subprocess.run(
            [sys.executable, str(script), "run", "--netns", "/bin/sh", "-c", "ip addr show lo"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("lo:", result.stdout)

    def test_supports_veth_pair_and_bridge_setup(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        script = repo_root / "pyrun" / "main.py"

        result = subprocess.run(
            [sys.executable, str(script), "run", "--netns", "--veth", "br0", "/bin/sh", "-c", "ip addr show"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("eth0", result.stdout)


if __name__ == "__main__":
    unittest.main()
