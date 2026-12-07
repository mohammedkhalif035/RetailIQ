# Changelog

## [1.0.0] — 2026-12-07

### Added
- Packaged the existing Python ETL source, SQL analytics, Power BI PBIX/DAX assets, and generated Excel report.
- Added setup documentation and a safe `.env.example` template.
- Added project architecture documentation.
- Added a consolidated known-issues register and nine individually documented issues.

### Security and packaging
- Excluded the local `.env`, virtual environment, Python bytecode/cache, local source workbook, and runtime log from the release package.
- Kept the original Online Retail II download instructions in the README.

### Notes
- This is a baseline release of work completed so far.
- Known issues remain open unless explicitly marked as partially mitigated or mitigated in the issue register.
- No claim is made that the pipeline has been refactored, optimized, or production-deployed in v1.
