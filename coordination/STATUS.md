# Engineering status

- Current sprint: HW-SPRINT-003. HW-007 and HW-008 were accepted as locally engineering-complete.
- Release: v0.1 preserved at `dbe4f19e45b5af54ed31fd1eca66ea883b984d3a`
- HW-005: Local preflight complete. GitHub access and publication deferred.
- HW-006: Hosted deployment and acceptance checks deferred.
- HW-007 complete: `a5280b8c244016df83b1fa2e274626334f2c016c`. Verified all NYC scores and boundaries, improved chart/map interpretation and accessibility, and fixed uploaded comparisons.
- Verification: 19 pytest cases, extended desktop and mobile Chrome smoke tests, and six axe scans with zero automatic violations. Manual accessibility checks remain.
- HW-008 complete: `a782f8fc98cf794ea7459d9fe0b60886071bc989`. Pilot kit and research summary prepared. Volunteer observations have yet to be collected.
- Pilot readiness verified on 2026-12-08. A fresh local Chrome session with external HTTP requests blocked passed the Astoria search and comparison, official map and score table, and CSV download. The kit uses plain-language prompts, a same-Mac workflow and private de-identified notes.
- Pilot status: ready to begin. Volunteer sessions and findings are pending.

## HW-SPRINT-003

- HW-009 complete: Official tree canopy joined by exact 2020 NTA code and displayed in Compare (`6e0458aba249cb206abab295f69778f2d63cac24`). 37 pytest tests passed. Public download returned 262 unique canopy records matching all 262 official boundaries. All 197 scored NTAs have canopy and 65 additional areas have canopy only. City terms are documented and the local snapshot is ignored.
- Next: HW-010 neighborhood profiles and canopy benchmark.
