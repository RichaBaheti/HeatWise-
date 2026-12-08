# HeatWise v0.5 local release

Released December 8, 2026 for local use. This release preserves v0.1 through v0.4 and adds privacy-conscious community activity reporting.

- **Activity Tracker.** Record, edit, and delete self-reported activities for an NYC statistical area. Optional fields include the related project and measured counts. Download a JSON backup to keep records beyond the session. Restoring a validated backup replaces the session list after confirmation.
- **Community Impact.** View filtered session totals, category and month charts, and neighborhood counts. Known zero stays distinct from Unknown. The summary CSV contains aggregates and coverage without activity descriptions or project titles.
- **Project Planner.** Start an activity form from a draft to reuse its title and neighborhood. Save and confirm a completed activity separately from planning.
- **Local pilot.** The protocol for 3–5 volunteers includes an anonymous note sheet and tasks covering neighborhood exploration through CSV and JSON exports. Volunteer findings are pending. [Pilot protocol](PILOT-V05.md)

Release verification includes the full automated test suite, existing and new Chrome browser suites, desktop and 390 px views, and targeted axe scanning. For commands, results, and the remaining manual checks, see [QA evidence](QA-SUMMARY.md). For permissions, privacy, attribution, and hosting prerequisites, see [launch readiness](LAUNCH-READINESS.md).
