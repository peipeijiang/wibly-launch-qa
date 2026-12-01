# Wibly Launch QA (`wibly-launch-qa`)

Pre-launch QA audit, e-commerce UX specification, reproducible Playwright probe scripts, and GitHub Issue tracker for Wibly Mexico (`MX` / `AT1` / `es`).

## Target

- **Landing Page:** `https://www.wibly.shop/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1`
- **Audit Date:** 2026-12-01
- **Full Audit Report:** [reports/wibly-qa-audit-2026-12-01.md](./reports/wibly-qa-audit-2026-12-01.md)

## Repository Layout

- `CLAUDE.md` — Repo instructions and agent skill pointers
- `GLOSSARY.md` — Domain vocabulary for Attribution Params, Region Context, PDP, PLP, Buy Box, and Server Quote
- `docs/agents/` — Configured issue tracker (`issue-tracker.md`), triage labels (`triage-labels.md`), and domain rules (`domain.md`)
- `reports/` — Pre-launch QA and e-commerce UX audit findings
- `scripts/` — Reproducible Playwright black-box probes (requires local Chrome + `playwright`)

## Tracking

All Spec and vertical-slice Tickets are tracked in [GitHub Issues](https://github.com/peipeijiang/wibly-launch-qa/issues).
