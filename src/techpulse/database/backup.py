"""
Back up the TechPulse database, and prove that a backup can be restored.

Usage from CLI:
    python -m techpulse.database.backup                            # create a backup
    python -m techpulse.database.backup --verify                   # create one and test-restore it
    python -m techpulse.database.backup --restore FILE --into NAME # restore into a NEW database

Restoring never touches an existing database: --into must name one that does not exist.
The daily collection also calls create_backup() after each successful run.
"""

from __future__ import annotations

import argparse
import logging
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from sqlalchemy import create_engine, text

from techpulse.database.connection import get_database_url, load_database_config

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKUP_DIR = PROJECT_ROOT / "data" / "backups"
# Only files with this prefix are ever pruned. Backups made by hand are kept.
AUTO_PREFIX = "techpulse_auto_"
KEEP_BACKUPS = 14
TOOL_TIMEOUT_SECONDS = 600
TABLES = ("jobs", "skills", "job_skills")

logger = logging.getLogger("techpulse.database.backup")


class BackupError(Exception):
    """Raised when a backup or restore fails."""


def find_pg_tool(name: str) -> str:
    """Find a PostgreSQL program in PG_BIN, on PATH, or in the default Windows folder."""
    pg_bin = os.getenv("PG_BIN", "").strip()
    if pg_bin:
        found = shutil.which(name, path=pg_bin)
        if not found:
            raise BackupError(f"{name} was not found in PG_BIN ({pg_bin}).")
        return found

    # Prefer the newest installed version: pg_dump refuses to dump a newer server.
    installs = Path(os.getenv("ProgramFiles", r"C:\Program Files")) / "PostgreSQL"
    versions = [p for p in installs.glob("*") if p.name.isdigit()]
    for version in sorted(versions, key=lambda p: int(p.name), reverse=True):
        found = shutil.which(name, path=str(version / "bin"))
        if found:
            return found

    found = shutil.which(name)
    if not found:
        raise BackupError(f"{name} was not found. Set PG_BIN to the PostgreSQL bin folder.")
    return found


def _run_pg_tool(name: str, database: str, args: List[str]) -> None:
    """Run a PostgreSQL program. The password goes in the environment, not the command line."""
    config = load_database_config()
    command = [
        find_pg_tool(name),
        "--host", config["host"],
        "--port", str(config["port"]),
        "--username", config["user"],
        "--dbname", database,
        "--no-password",
        *args,
    ]
    try:
        result = subprocess.run(
            command,
            env={**os.environ, "PGPASSWORD": config["password"]},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=TOOL_TIMEOUT_SECONDS,
            # The scheduled run has no console, so do not let one flash up (Windows only).
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise BackupError(f"{name} could not finish: {type(exc).__name__}") from exc
    if result.returncode != 0:
        raise BackupError(f"{name} failed: {result.stderr.strip()[-500:]}")


def prune_backups(directory: Path, keep: int = KEEP_BACKUPS) -> int:
    """Delete all but the newest automatic backups. Returns how many were deleted."""
    # Names contain the timestamp, so sorting by name sorts by age.
    old_files = sorted(directory.glob(f"{AUTO_PREFIX}*.dump"), reverse=True)[max(keep, 1):]
    for file in old_files:
        file.unlink()
    return len(old_files)


def create_backup(directory: Path = BACKUP_DIR, keep: int = KEEP_BACKUPS) -> Path:
    """
    Write a compressed backup, then prune old automatic ones.

    If BACKUP_COPY_DIR is set, a second copy is kept there, for example in a cloud-synced
    folder, so that losing this disk does not lose the backups too.
    """
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{AUTO_PREFIX}{datetime.now():%Y%m%d_%H%M%S}.dump"
    # Dump under another name first, so an interrupted run never looks like a good backup.
    partial = target.with_suffix(".partial")
    try:
        _run_pg_tool(
            "pg_dump",
            load_database_config()["database"],
            ["--format=custom", "--file", str(partial)],
        )
        partial.replace(target)
    finally:
        partial.unlink(missing_ok=True)
    prune_backups(directory, keep)
    logger.info("Backup written: %s (%d KB)", target.name, target.stat().st_size // 1024)

    copy_dir = os.getenv("BACKUP_COPY_DIR", "").strip()
    if copy_dir:
        try:
            Path(copy_dir).mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, Path(copy_dir) / target.name)
            prune_backups(Path(copy_dir), keep)
        except OSError as exc:
            raise BackupError(f"Backup saved, but the copy to BACKUP_COPY_DIR failed: {exc}") from exc
    return target


def _admin_execute(statement: str) -> None:
    """Run a CREATE or DROP DATABASE statement, which cannot run inside a transaction."""
    engine = create_engine(
        get_database_url().set(database="postgres"), isolation_level="AUTOCOMMIT"
    )
    try:
        with engine.connect() as connection:
            connection.execute(text(statement))
    finally:
        engine.dispose()


def _check_name(name: str) -> str:
    """Allow only simple database names, because they cannot be sent as SQL parameters."""
    if not (name.isascii() and name.isidentifier() and len(name) <= 63):
        raise BackupError("Use only letters, digits and underscores in the database name.")
    return name


def restore_backup(backup: Path, into: str) -> Dict[str, int]:
    """Restore a backup into a new database. Returns the row count of each table."""
    _check_name(into)
    if not backup.is_file():
        raise BackupError(f"Backup not found: {backup}")
    # Fails if the database exists, so existing data can never be overwritten.
    _admin_execute(f'CREATE DATABASE "{into}"')
    _run_pg_tool("pg_restore", into, ["--no-owner", "--exit-on-error", str(backup)])

    engine = create_engine(get_database_url().set(database=into))
    try:
        with engine.connect() as connection:
            return {
                table: connection.scalar(text(f"SELECT count(*) FROM {table}")) or 0
                for table in TABLES
            }
    finally:
        engine.dispose()


def verify_backup(backup: Path) -> Dict[str, int]:
    """Restore a backup into a temporary database, count its rows, and drop that database."""
    # Unique per run, so the cleanup can only ever drop the database created here.
    name = f"techpulse_restore_check_{datetime.now():%Y%m%d%H%M%S%f}"
    try:
        counts = restore_backup(backup, name)
    finally:
        _admin_execute(f'DROP DATABASE IF EXISTS "{name}"')
    if not counts["jobs"]:
        raise BackupError("The backup restored, but it contains no jobs.")
    return counts


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entrypoint. Returns the process exit code."""
    parser = argparse.ArgumentParser(description="Back up or restore the TechPulse database.")
    parser.add_argument("--verify", action="store_true", help="test-restore the new backup")
    parser.add_argument("--restore", type=Path, metavar="FILE", help="backup file to restore")
    parser.add_argument("--into", metavar="NAME", help="new database to restore into")
    args = parser.parse_args(argv)
    if bool(args.restore) != bool(args.into):
        parser.error("--restore and --into must be used together")
    if args.restore and args.verify:
        parser.error("--verify applies only when creating a backup")

    try:
        if args.restore:
            counts = restore_backup(args.restore, args.into)
            print(f"Restored into '{args.into}': {counts}")
            print("To use it, set DB_NAME to that name in .env and restart the API.")
            return 0
        backup = create_backup()
        print(f"Backup: {backup}")
        if args.verify:
            print(f"Test restore OK: {verify_backup(backup)}")
        return 0
    except Exception as exc:
        # SQLAlchemy messages can be long; the first line says what went wrong.
        print(f"FAILED: {str(exc).splitlines()[0] if str(exc) else type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
