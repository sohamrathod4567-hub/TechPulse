# When something goes wrong

Run commands in PowerShell from the repo root, after `$env:PYTHONPATH='src'`. Get things working first, then look for the cause.

## A change broke the app

1. Undo it: `git revert <commit>` (for a merged pull request, `git revert -m 1 <merge commit>`).
2. If `requirements.txt` changed, run `.venv\Scripts\python.exe -m pip install --only-binary :all: -r requirements.txt`.
3. Restart the API and the dashboard, then check `http://127.0.0.1:8000/health` and open each page.

This does not undo changes to the data. For that, restore a backup.

## Data is lost or wrong

1. Stop the daily run, so it does not add to the problem:
   `Disable-ScheduledTask -TaskName 'TechPulse Daily Job Collection'`
2. Pick a file from `data\backups\`, or from your `BACKUP_COPY_DIR`.
3. Restore it into a **new** database. The current one is not changed:
   `.venv\Scripts\python.exe -m techpulse.database.backup --restore data\backups\<file>.dump --into techpulse_restored`
4. Check the row counts it prints. Set `DB_NAME=techpulse_restored` in `.env`, then restart the API.
5. Turn the daily run back on: `Enable-ScheduledTask -TaskName 'TechPulse Daily Job Collection'`

If a restore fails partway, it leaves an incomplete database behind. Use another name for the next attempt.

## The daily run failed

Read the end of `data\logs\daily_collect.log`.

| Message | Meaning |
| --- | --- |
| `DAILY RUN FAILED` | No complete collection. Check that PostgreSQL is running and the network works |
| `DAILY BACKUP FAILED` | The jobs were saved, but not backed up. If `pg_dump` was not found, set `PG_BIN` in `.env` |

## A password or key leaked

Change it where it is used (for the database: `ALTER ROLE ... PASSWORD ...`), then update `.env`. Deleting it from Git is not enough, because the history and other copies still have it.

## Regular checks

- **Every three months, and before changing a table:** `.venv\Scripts\python.exe -m techpulse.database.backup --verify`
- **After any data loss or outage:** write down what happened and what will change.
