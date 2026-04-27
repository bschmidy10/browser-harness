# Changelog

## 0.2.0 - 2026-04-27

### Changed

- Moved the runtime into the `browser_harness` package for cleaner imports, wheel portability, and a more logical project layout.
- Bundled `SKILL.md`, `install.md`, docs, domain skills, interaction skills, and placeholder skill folders as package data.
- Updated console scripts to point to `browser_harness.run:main`; `browser-harness` and `bh` now share the same entry point.
- Simplified packaging metadata by replacing the long per-folder data-file table with package discovery and package data globs.
- Updated README, install instructions, and skill docs for the package layout.

### Added

- Added `browser-harness --skills [--write]` for printing or refreshing the generated domain-skill index.
- Added `browser_harness/domain-skills/index.md` generated from domain-skill frontmatter.
- Added memory/CLI tests covering package data, command dispatch, skill-index generation, and daemon startup.

### Fixed

- Started the daemon with the current Python executable instead of relying on `uv run daemon.py`.
- Preserved compatibility for task snippets that import helper modules while running inside the `browser-harness` CLI.
- Refreshed Amazon skill freshness after a live public-search HTML check on 2026-04-27.
