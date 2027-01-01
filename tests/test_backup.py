"""Tests for database backups. No real database or PostgreSQL program is used."""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from techpulse.database import backup

CONFIG = {"user": "u", "password": "s3cret-pw", "host": "h", "port": 5432, "database": "techpulse"}


def _fake_dump(name, database, args):
    Path(args[args.index("--file") + 1]).write_bytes(b"dump")


class TestBackup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "backups"
        self.copy_dir = Path(tmp.name) / "copy"
        for patcher in (
            patch.object(backup, "load_database_config", return_value=CONFIG),
            patch.dict(os.environ, {"BACKUP_COPY_DIR": ""}),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def _names(self, directory):
        return sorted(f.name for f in directory.iterdir())

    def test_prunes_old_automatic_backups_but_keeps_manual_ones(self):
        self.dir.mkdir()
        manual = "techpulse_before_repair_20200101.dump"
        for name in (manual, *(f"techpulse_auto_2020010{day}_090000.dump" for day in (1, 2, 3))):
            (self.dir / name).write_bytes(b"x")
        with patch.object(backup, "_run_pg_tool", side_effect=_fake_dump):
            created = backup.create_backup(self.dir, keep=2)
        self.assertEqual(
            self._names(self.dir),
            sorted([manual, "techpulse_auto_20200103_090000.dump", created.name]),
        )

    def test_failed_dump_leaves_no_file_and_keeps_old_backups(self):
        self.dir.mkdir()
        old = self.dir / "techpulse_auto_20200101_090000.dump"
        old.write_bytes(b"x")

        def fail(name, database, args):
            _fake_dump(name, database, args)
            raise backup.BackupError("pg_dump failed")

        with patch.object(backup, "_run_pg_tool", side_effect=fail):
            with self.assertRaises(backup.BackupError):
                backup.create_backup(self.dir, keep=1)
        self.assertEqual(self._names(self.dir), [old.name])

    def test_second_copy(self):
        with patch.dict(os.environ, {"BACKUP_COPY_DIR": str(self.copy_dir)}):
            with patch.object(backup, "_run_pg_tool", side_effect=_fake_dump):
                created = backup.create_backup(self.dir)
        self.assertEqual(self._names(self.copy_dir), [created.name])

    def test_password_is_never_on_the_command_line_or_in_errors(self):
        failed = SimpleNamespace(returncode=1, stderr="connection refused")
        with patch.object(backup, "find_pg_tool", return_value="pg_dump"):
            with patch.object(subprocess, "run", return_value=failed) as run:
                with self.assertRaises(backup.BackupError) as ctx:
                    backup._run_pg_tool("pg_dump", "techpulse", [])
        self.assertNotIn(CONFIG["password"], " ".join(run.call_args.args[0]))
        self.assertEqual(run.call_args.kwargs["env"]["PGPASSWORD"], CONFIG["password"])
        self.assertNotIn(CONFIG["password"], str(ctx.exception))

    def test_restore_rejects_unsafe_names_before_touching_the_server(self):
        with patch.object(backup, "_admin_execute") as execute:
            for name in ('x"; DROP DATABASE techpulse; --', "", "a b", "a-b", "a" * 64):
                with self.subTest(name=name), self.assertRaises(backup.BackupError):
                    backup.restore_backup(self.dir / "x.dump", name)
        execute.assert_not_called()

    def test_verify_drops_only_its_own_database_even_on_failure(self):
        with patch.object(backup, "_admin_execute") as execute:
            with patch.object(backup, "restore_backup", side_effect=backup.BackupError("bad")) as run:
                with self.assertRaises(backup.BackupError):
                    backup.verify_backup(Path("x.dump"))
        name = run.call_args.args[1]
        self.assertTrue(name.startswith("techpulse_restore_check_"))
        execute.assert_called_once_with(f'DROP DATABASE IF EXISTS "{name}"')

    def test_verify_rejects_an_empty_backup(self):
        with patch.object(backup, "_admin_execute"):
            with patch.object(backup, "restore_backup", return_value={"jobs": 0}):
                with self.assertRaises(backup.BackupError):
                    backup.verify_backup(Path("x.dump"))

    def test_restore_needs_both_arguments(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            backup.main(["--restore", "x.dump"])


if __name__ == "__main__":
    unittest.main()
