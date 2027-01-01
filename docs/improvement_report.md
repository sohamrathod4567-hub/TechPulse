# TechPulse: how to make it better

29 December 2026

> **Update, later on 29 December:** items 1, 2, 4, 5, 6, 7, 8 and 10 are done, except the hand-labelled skill check in item 10. Item 9 is done in simpler form: non-tech jobs are filtered during collection, without an `is_tech` column. `requirements.txt` is now UTF-8 and lists `python-multipart`. Item 8 stores the normalized name in `location` instead of adding columns.
>
> | Measure | Before | After |
> | --- | --- | --- |
> | Jobs collected per run | 300 | 1,475 (755 kept as tech) |
> | Newly collected jobs with a skill | 42% (all jobs) | 74% |
> | Spellings of Zurich | 9 | 1 |
> | Jobs with broken text | 74 | 0 |
>
> Later still: the work is committed (3), jobs not seen for 30 days are hidden (11), and collection runs daily (12).
>
> On 30 December, resumes are matched to jobs (13), with a simpler score than the one described below.
>
> On 31 December: Ruff and a dependency check run in CI, all packages are pinned, resume uploads have limits on PDF pages, unpacked DOCX size and text length, and the database is backed up after each daily run.
>
> On 1 January 2027: company, job title, location and skill bars open the matching jobs (15, except filters in the URL).
>
> **Still open:** the rest of priority 3, and priority 4. The rest of this report describes the app before these fixes.

## Summary

**The app is well built, but its data is not yet good enough for the conclusions it shows.** The layers are cleanly separated, all 419 tests pass, and every endpoint I timed except the first `/health` call answered in under 40 ms. The weak point is what goes into the database.

Do these three things first:

1. **Fix the data**: collect more pages, filter out non-tech jobs, merge duplicate city names, and mark old jobs as closed.
2. **Finish the resume feature**: correct its privacy claim, then match resumes to actual jobs.
3. **Connect the pages**: filter jobs by skill, sort by newest, and click from a chart to the jobs behind it.

More visual polish should wait. The UI already looks good, and it has had most of the recent effort.

### How I checked

I read the backend and ETL code, the main frontend modules and the existing docs. I ran the tests, queried your local database read-only, called the first three pages of the Arbeitnow API, and ran the app to look at it. I did not review all of the CSS and JavaScript in `theme.py`, and I did not do a full security review or load test.

## What is wrong with the data

Your database holds 546 jobs, loaded in two runs (24 November and 25 December).

| Problem | Evidence | Effect |
| --- | --- | --- |
| Only the first API page is collected | `JobCollector.run()` calls `fetch_jobs()` once. Pages 2 and 3 each had 300 more jobs, with no overlap between pages 1 and 2 | Most available jobs are missed |
| Most jobs have no skills | 319 of 546 (58%) | Skill charts describe only 42% of the jobs |
| Many jobs are not tech jobs | About 83 titles match marketing, sales, finance, recruiting and similar. Examples: "Finance Manager", "Marketing Manager" | Every total and ranking is diluted |
| The taxonomy has gaps | 64 jobs with tech-sounding titles have no skills. SAP appears in 22 jobs, Jira in 17, Figma in 16, Rust in 10 and Ansible in 9; none are tracked | Real demand is invisible |
| One city has many names | Zurich has 9 spellings, such as "Zurich HQ", "Zürich" and "Zurich, Switzerland". Berlin and Amsterdam have 5 each | City rankings and comparisons are wrong |
| Jobs never expire | No code marks a job as closed | "Active listings" really means "ever collected" |
| Some text is badly decoded | 74 jobs contain leftovers such as `&nbsp;` or `&amp;` | Users see broken text |

## Priority 1: fix now

Effort: **S** is a few hours, **M** is one to three days, **L** is a week or more, for one developer.

| # | Change | Where | Effort |
| --- | --- | --- | --- |
| 1 | **Correct the resume privacy claim.** The page says files are "never saved to disk", but the server writes uploads over 1 MB to a temporary file while processing them. I confirmed this with a 2 MB upload. Change the wording to "not stored after processing", or keep uploads in memory | `resume_analyzer.py`, upload route | S |
| 2 | **Show the right upload limit.** The uploader says "200MB per file" next to text saying 5 MB. Set `maxUploadSize = 5` | `.streamlit/config.toml` | S |
| 3 | **Commit the resume work.** It is finished enough to pass its tests, but exists only on your machine. Update the README too, which still lists it as planned | Git, `README.md` | S |
| 4 | **Collect several pages**, with a page limit, a pause between calls, and retries. Arbeitnow asks users not to abuse the API and to link back, so add a credit link | `job_collector.py` | S |
| 5 | **Sort jobs newest first.** `/jobs` sorts by ID, so the first page shows November jobs before December ones | `api/main.py` | S |
| 6 | **Decode HTML twice where needed**, then clean the existing rows | `data_cleaner.py` | S |
| 7 | **Stop saying "real-time" and "active".** Show "Last updated 25 Dec" instead, from a new field in `/analytics/overview` | API, views | S |

## Priority 2: make the numbers trustworthy

**8. Normalise locations (M).** Add `city` and `country` columns and keep the original text. A small alias table for the top 30 places would cover most jobs. This also helps the Location page, whose dropdown stops at 50 of 175 locations.

**9. Filter non-tech jobs properly (M).** The current filter keeps any job unless its title matches a short block list. In the 900 live jobs I tested, it kept 830. Score each job from its title, tags and skills, and save the result as `is_tech`. Do not delete rejected jobs, so you can check mistakes.

**10. Grow the taxonomy (M).** Start with SAP, Jira, Figma, Rust, Ansible, Power BI, Tableau, Salesforce, GraphQL and Grafana. Fix these known errors at the same time:

- `Languages: Go` and a bulleted `Go` are missed, which matters most for resumes.
- `Spring, Hibernate` and `Swift, UIKit` are missed.
- "elk", the animal, is detected as Elasticsearch.

Label about 100 jobs by hand and measure precision and recall, so you know whether each change helps.

**11. Track the life of a job (M).** Add `last_seen_at` and `is_active`. Mark a job closed only after a full collection misses it several times. Collecting one page is not enough, because a job drops off page 1 simply by getting older. This step also makes trends possible.

**12. Run the ETL on a schedule (S to M).** Use Windows Task Scheduler locally, or a scheduled job once hosted. Save each run's counts and errors to an `etl_runs` table. Do this early: trend charts need history that you cannot collect later.

## Priority 3: make it useful to a job seeker

**13. Match resumes to jobs (M).** This is the feature most likely to make people come back. The skills for both sides already exist, so a first version needs no AI:

- Rank jobs by how many of their skills the resume has, giving rare skills more weight.
- Show matched and missing skills for each job.
- Suggest the skill that would open up the most additional jobs.

Do items 9 and 10 first, because 58% of jobs currently cannot be matched. "Taxonomy Coverage" should then go: 11% looks like a bad score, but nobody needs all 66 skills.

**14. Search by skill (S to M).** Job Explorer searches titles only, although its hint suggests typing "Python". Add a skill filter to `/jobs`, show skills on each job, and search descriptions too.

**15. Link the pages (S).** Clicking Python, Berlin or a company in a chart should open the matching jobs. Put the page and filters in the URL so views can be shared and survive a refresh.

**16. Show trends (M, after item 12).** "Python demand is up 12% this month" is more useful than a static count. Normalise by the number of jobs collected, or a bigger collection will look like growth.

**17. Improve Market Overview (S).** The "Top Hiring Job Titles" chart says little: 537 of 546 titles are unique, so its bars are all 2 or 3. Group titles into roles such as Backend, Data and DevOps.

**Later:** salary data, saved searches with email alerts, and more job sources. Check each source's terms first.

## Priority 4: engineering

| Change | Why | Effort |
| --- | --- | --- |
| Add Alembic migrations | Items 8, 9 and 11 all change tables, and `init_db` cannot alter existing ones. **Do this before them** | S |
| Test against PostgreSQL in CI | Loader tests use mocks, so the real upsert is never tested | S |
| Run Ruff in CI | It is configured but not installed or run | S |
| Split `api/main.py` (about 900 lines) into routers | Jobs, analytics and resume are separate concerns | S |
| Split `theme.py` (about 3,500 lines) into CSS and JS files | It has 430 lines using `!important` and relies on Streamlit internals, so upgrades are risky | M |
| Return a short job form from `/jobs` | A 20-job page is 79 to 132 KB because it includes full descriptions. The preview pane would then need the detail endpoint | S |
| Save `requirements.txt` as UTF-8 and list `python-multipart` | The upload route needs that package, which is only installed because Streamlit happens to need it | S |
| Add Docker Compose | One command to start the database, API and dashboard | M |

### Before putting it online

The app has no login or rate limits. That is fine on your own machine. Before hosting it publicly:

- Limit the rate of resume uploads, and cap PDF pages and unpacked DOCX size, since a small file can expand into a very large one.
- Use HTTPS, and keep the API private so only the dashboard can reach it.
- Use a database account with only the permissions it needs, not `postgres`.

## Suggested order

| Step | Work | Result |
| --- | --- | --- |
| 1 | Items 1 to 7 | Honest labels, more jobs, resume feature saved |
| 2 | Migrations, PostgreSQL tests, scheduled ETL (12) | Safe to change tables; history starts building |
| 3 | Items 8 to 11 | Numbers you can trust |
| 4 | Items 13 to 15 | A tool people can use to find a job |
| 5 | Trends (16), roles (17), Docker, hosting | Ready to show publicly |

**Track these to see whether it is working:**

| Measure | Now | Target |
| --- | --- | --- |
| Tech jobs with at least one skill | Unknown (42% of all jobs) | 85% |
| Spellings of Zurich | 9 | 1 |
| Jobs collected per run | 300 | 1,500 or more |
| Age of newest data | 4 days | Under 1 day |

The targets are my suggestions, not benchmarks.
