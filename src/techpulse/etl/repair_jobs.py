"""
Re-apply the current cleaning rules to jobs already stored in the database.

Use after changing the cleaning, location, or tech-filter rules. By default it
only reports what would change.

Usage from CLI:
    python -m techpulse.etl.repair_jobs                           # report only
    python -m techpulse.etl.repair_jobs --apply                   # fix text and locations
    python -m techpulse.etl.repair_jobs --apply --remove-non-tech # also delete non-tech jobs

Run techpulse.etl.skill_backfill afterwards to refresh job skills.
"""

from __future__ import annotations

import argparse
import html
import logging
from dataclasses import dataclass, field
from typing import List, Optional

from sqlalchemy import Engine, delete, select, update
from sqlalchemy.orm import Session

from techpulse.database.connection import get_engine
from techpulse.database.models import Job
from techpulse.etl.data_cleaner import _is_tech_or_relevant_job, clean_residual_markup
from techpulse.etl.location_normalizer import is_remote_location, normalize_location

logger = logging.getLogger("techpulse.etl.repair_jobs")


@dataclass
class RepairReport:
    """What a repair run changed, or would change."""

    total_jobs: int = 0
    text_fixed: int = 0
    locations_fixed: int = 0
    remote_fixed: int = 0
    non_tech_titles: List[str] = field(default_factory=list)
    applied: bool = False
    removed: int = 0


def repair_jobs(
    engine: Optional[Engine] = None,
    apply: bool = False,
    remove_non_tech: bool = False,
) -> RepairReport:
    """Clean stored jobs in one transaction. Writes nothing unless apply is True."""
    report = RepairReport(applied=apply)
    non_tech_ids: List[int] = []

    with Session(bind=engine or get_engine()) as session, session.begin():
        for job in session.scalars(select(Job).order_by(Job.id)).all():
            report.total_jobs += 1
            title = html.unescape(job.title).strip() or job.title
            company = html.unescape(job.company_name).strip() or job.company_name
            description = clean_residual_markup(job.description) or job.description
            location = normalize_location(job.location)
            remote = job.remote or is_remote_location(job.location)

            text_changed = (title, company, description) != (
                job.title,
                job.company_name,
                job.description,
            )
            report.text_fixed += text_changed
            report.locations_fixed += location != job.location
            report.remote_fixed += remote != job.remote

            if not _is_tech_or_relevant_job(title, description):
                report.non_tech_titles.append(title)
                non_tech_ids.append(job.id)

            if apply and (text_changed or location != job.location or remote != job.remote):
                session.execute(
                    update(Job)
                    .where(Job.id == job.id)
                    .values(
                        title=title,
                        company_name=company,
                        description=description,
                        location=location,
                        remote=remote,
                        # Keep "last collected" honest: a repair is not a collection
                        updated_at=job.updated_at,
                    )
                    .execution_options(synchronize_session=False)
                )

        if apply and remove_non_tech and non_tech_ids:
            session.execute(
                delete(Job)
                .where(Job.id.in_(non_tech_ids))
                .execution_options(synchronize_session=False)
            )
            report.removed = len(non_tech_ids)

    return report


def main(argv: Optional[List[str]] = None) -> None:
    """CLI entrypoint for repairing stored jobs."""
    parser = argparse.ArgumentParser(description="Re-apply cleaning rules to stored jobs.")
    parser.add_argument("--apply", action="store_true", help="Write changes to the database.")
    parser.add_argument(
        "--remove-non-tech",
        action="store_true",
        help="With --apply, also delete jobs that do not look technical.",
    )
    args = parser.parse_args(argv)
    if args.remove_non_tech and not args.apply:
        parser.error("--remove-non-tech requires --apply")

    report = repair_jobs(apply=args.apply, remove_non_tech=args.remove_non_tech)
    print(f"Mode               : {'APPLIED' if report.applied else 'report only (use --apply)'}")
    print(f"Jobs checked       : {report.total_jobs}")
    print(f"Text fixed         : {report.text_fixed}")
    print(f"Locations fixed    : {report.locations_fixed}")
    print(f"Remote flags fixed : {report.remote_fixed}")
    print(f"Non-tech jobs      : {len(report.non_tech_titles)} (removed: {report.removed})")
    for title in report.non_tech_titles:
        print(f"  - {title}")


if __name__ == "__main__":
    main()


__all__ = ["RepairReport", "repair_jobs", "main"]
