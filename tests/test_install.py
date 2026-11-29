"""Installer checks: local files only, no Claude process or model calls."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="readme-loop install ")
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.dest = self.home / ".claude/skills/readme-loop"

    def run_install(self, *args, script=None, path=None):
        return subprocess.run(
            ["bash", str(script or ROOT / "scripts/install.sh"), *args],
            cwd=self.home, env={**os.environ, "HOME": str(self.home),
                                "PATH": path if path is not None else os.environ["PATH"]},
            capture_output=True, text=True,
        )

    def test_install_copies_only_the_skill_and_current_tools(self):
        result = self.run_install("--claude")
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = {Path(p) for p in (
            "SKILL.md", "README.md", "scripts/install.sh", "scripts/check.py",
            "tests/test_install.py", "tests/test_check.py",
        )}
        actual = {p.relative_to(self.dest) for p in self.dest.rglob("*") if p.is_file()}
        self.assertEqual(actual, expected)
        for path in expected:
            self.assertEqual((ROOT / path).read_bytes(), (self.dest / path).read_bytes(), str(path))

    def test_pi_and_codex_paths_and_overwrite_protection(self):
        for flag, folder in (("--pi", ".pi/agent/skills"), ("--codex", ".agents/skills")):
            with self.subTest(flag=flag):
                dest = self.home / folder / "readme-loop"
                result = self.run_install(flag)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual((dest / "SKILL.md").read_bytes(), (ROOT / "SKILL.md").read_bytes())
                self.assertEqual((dest / "scripts/check.py").read_bytes(), (ROOT / "scripts/check.py").read_bytes())
                self.assertFalse((dest / "scripts/loop.sh").exists())
                (dest / "SKILL.md").write_text("owner changes")
                self.assertNotEqual(self.run_install(flag).returncode, 0)
                self.assertEqual((dest / "SKILL.md").read_text(), "owner changes")

    def test_existing_installation_is_preserved(self):
        self.dest.mkdir(parents=True)
        marker = self.dest / "SKILL.md"
        marker.write_text("owner changes")
        result = self.run_install("--claude")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Installed:", result.stdout)
        self.assertIn(str(self.dest), result.stderr)
        self.assertIn("backup outside the skills directory", result.stderr)
        self.assertIn("--claude", result.stderr)
        self.assertEqual(marker.read_text(), "owner changes")
        self.assertEqual(list(self.dest.iterdir()), [marker])

        backup = self.home / "skill backup"
        self.dest.rename(backup)
        retry = self.run_install("--claude")
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertEqual((backup / marker.name).read_text(), "owner changes")
        self.assertEqual((self.dest / "SKILL.md").read_bytes(), (ROOT / "SKILL.md").read_bytes())

    def test_blocked_parent_has_distinct_diagnostic_and_preserves_file(self):
        self.dest.parent.parent.mkdir()
        self.dest.parent.write_text("owner changes")
        result = self.run_install("--claude")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Check that the parent path", result.stderr)
        self.assertNotIn("backup outside", result.stderr)
        self.assertNotIn("Installed:", result.stdout)
        self.assertEqual(self.dest.parent.read_text(), "owner changes")

    def test_symlink_is_not_followed(self):
        self.dest.parent.mkdir(parents=True)
        target = self.home / "owner-data"
        target.mkdir()
        self.dest.symlink_to(target, target_is_directory=True)
        result = self.run_install("--claude")
        self.assertEqual(result.returncode, 1)
        self.assertIn("move the link, not its target", result.stderr)
        self.assertEqual(self.dest.readlink(), target)
        self.assertEqual(list(target.iterdir()), [])

    def test_help_and_invalid_arguments_do_not_install(self):
        self.assertEqual(self.run_install("--help").returncode, 0)
        for args in ((), ("--unknown",), ("--claude", "extra")):
            self.assertEqual(self.run_install(*args).returncode, 2)
        self.assertFalse(self.dest.parent.exists())

    def test_partial_copy_reports_failure_without_cleaning_up_or_claiming_success(self):
        bin_dir = self.home / "bin"
        bin_dir.mkdir()
        cp = bin_dir / "cp"
        cp.write_text('#!/bin/bash\nprintf partial > "${!#}/copied-marker"\nexit 1\n')
        cp.chmod(0o700)
        result = self.run_install("--claude", path=f'{bin_dir}:{os.environ["PATH"]}')
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Installed:", result.stdout)
        self.assertIn("partial installation may remain", result.stderr)
        self.assertIn(str(self.dest), result.stderr)
        self.assertIn("backup outside the skills directory", result.stderr)
        self.assertIn("bash scripts/install.sh --claude", result.stderr)
        self.assertEqual((self.dest / "copied-marker").read_text(), "partial")

        backup = self.home / "partial backup"
        self.dest.rename(backup)
        retry = self.run_install("--claude")
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertEqual((backup / "copied-marker").read_text(), "partial")
        self.assertEqual((self.dest / "SKILL.md").read_bytes(), (ROOT / "SKILL.md").read_bytes())

    def test_missing_package_does_not_create_destination(self):
        incomplete = self.home / "incomplete/scripts"
        incomplete.mkdir(parents=True)
        script = incomplete / "install.sh"
        script.write_bytes((ROOT / "scripts/install.sh").read_bytes())
        self.assertNotEqual(self.run_install("--claude", script=script).returncode, 0)
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()
