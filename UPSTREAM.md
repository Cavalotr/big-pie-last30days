# Upstream dependency

This adapter integrates the upstream project at https://github.com/mvanhorn/last30days-skill.

- Upstream version observed while preparing this adapter: v5.1.2.
- Upstream engine requirements include Python 3.12+ and Node.js.
- The upstream project documents its engine as a local Python runtime; this adapter invokes its `skills/last30days/scripts/last30days.py` entrypoint.
- Review the upstream `SKILL.md`, runtime reference, source requirements, and setup guide before production deployment. Provider credentials and optional sources vary.
- The Dockerfile currently defaults to `main` for convenience. Set `LAST30DAYS_GIT_REF` to a reviewed release tag or commit for reproducible builds.

The upstream project is MIT-licensed. Its copyright and license notice are reproduced in `UPSTREAM-LICENSE`.
