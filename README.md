# Data Center Local

A map of every local and state permitting action on data centers across the US: rezonings, conditional uses, site plans, ordinances and moratoria, lawsuits, and air permits for backup and on-site generation.

- `public/index.html`: the site (single page, no framework)
- `public/data.json`: the tracker rows (Date, State, Locality, Action type, Project, Outcome, Next date, MW, Developer, Body, Utility, Source tier, Source, Added, Status, Market). Updated each weekday.
- `scripts/build-geo.js`: builds `public/geo.json` (US states and counties, Albers USA) from `us-atlas` at deploy time.
- `scripts/sheet-to-data.py`: rebuilds `public/data.json` from the "US Local" sheet of the Data Center News Tracker. A cloud scheduled task runs it each weekday at 08:30 London, after the 07:40 research run fills the Sheet, and pushes the result to `main`. It refuses to write if the read looks incomplete.

Deploys on Vercel on every push to `main`.
