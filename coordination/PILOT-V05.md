# HeatWise v0.5 local volunteer pilot

Use this with 3–5 volunteers. Allow 15–20 minutes each. The [v0.4 protocol](PILOT-V04.md) and [original kit](PILOT.md) remain available. No v0.5 volunteer findings have been collected.

## Set up

On the facilitator’s Mac, run the app from the HeatWise directory using the installed Python 3.11 environment.

```bash
.venv/bin/python -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8766
```

Open http://127.0.0.1:8766 in a fresh private browser. Use a narrow window in one session if possible. Ask for no account or personal details. Use fictional activities in this isolated session only. Do not enter the test activity in any real reporting file. Delete test downloads before sharing the device again.

“Each task is optional. We are testing whether the app is clear. Use the example project and made-up activity details. Leave out names or contact information.”

## Tasks

1. **Explore and analyze.** On the map, find Astoria (Central), open its profile, and tell the facilitator what the HVI and tree canopy values describe.
2. **Plan.** Open Project Planner from the profile. Choose a template, edit an activity, and show where a draft proposal can be downloaded.
3. **Document.** Select **Start activity from this draft**. Explain whether a record exists yet. Add a fictional activity, “Walked two example sites,” with a count of 2 locations and a blank participant count. Confirm that the example took place as part of the exercise and save it.
4. **Review.** Find the activity on Community Impact. Explain why participants reads Unknown. Find where the records are labeled as self-reported.
5. **Keep a copy.** Find the JSON backup and the dashboard CSV. Ask which one can restore editable activities. If practical, download the JSON, delete the test record, and restore it. Finish by deleting the test record and test downloads.

## Anonymous note sheet

Session code ______  |  App revision ______  |  Width: narrow / wider

| Task | Outcome | Where did the volunteer hesitate? |
| --- | --- | --- |
| Explore and analyze | Independent / hint / incomplete / skipped | |
| Plan | Independent / hint / incomplete / skipped | |
| Document | Independent / hint / incomplete / skipped | |
| Review | Independent / hint / incomplete / skipped | |
| Keep a copy | Independent / hint / incomplete / skipped | |

Ask what they thought had been confirmed, and which instruction or label they would change. Keep short anonymous notes outside Git and cloud-synced folders. Do not record names, contact details, recordings, or identification clues. Tally outcomes by task, with a denominator and skipped responses shown separately. Keep internal engineering checks separate from volunteer findings.
