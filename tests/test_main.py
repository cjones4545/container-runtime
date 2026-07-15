import subprocess
import sys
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


if __name__ == "__main__":
    unittest.main()
