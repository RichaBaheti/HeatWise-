# HeatWise v0.4 volunteer pilot extension

The original pilot remains in [PILOT.md](PILOT.md). Use this extension with 3–5 volunteers on the facilitator’s Mac. Allow about 15 minutes. The extension is ready for use. No volunteer sessions or feedback have been recorded.

## Prepare

Run the local app from the repository with Python 3.11 and the installed requirements:

```bash
.venv/bin/python -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8766
```

Open http://127.0.0.1:8766 in a fresh private browser window. Use the NYC official dataset and a local cache prepared with `python -m canopy` if the session needs to work offline. Use a narrow browser window for at least one session if practical. Use a device the facilitator controls. Volunteers need no account or public upload.

Say: “We’re testing the app. Each task and question is optional. You can stop any time. Please use the example area and fictional project details. We’ll note which actions are clear or confusing.”

## Ask one task at a time

1. Open **Overview → Map**. Find **Astoria (Central)** using the map’s neighborhood picker. Identify the selected outline and open the neighborhood profile.
2. Read the HVI and tree canopy values. Ask the volunteer to explain what the two values mean and whether either tells them today’s outdoor temperature.
3. Select **Plan a project for this neighborhood**. Choose **Extreme-heat awareness** and apply its template. Ask what the proposed measures are meant to count.
4. Replace one activity with a fictional example, such as “Check a draft handout with a school club.” Visit **Research methods** and return to **Project Planner**. Check that the edit remains.
5. Select **Prepare draft proposal**, then **Download draft proposal (PDF)**. Find the edited text and explain whether the project or its partners have been approved. If they prefer to skip downloading, ask them to point out where they would do it.

After the questions, clarify that Astoria (Central) has historical HVI 2 of 5 and 2021 tree canopy of 13.69%. The PDF describes a draft, and its proposed measures and partners still need confirmation. Remove fictional test downloads when finished.

## Optional feedback and notes

Ask where they hesitated, what the proposal label meant, and what one label or step they would change. Record a code such as P01, the app revision, window width group, and whether each task was completed independently, with a hint, incomplete, or skipped. Keep short non-identifying paraphrases in a private local file outside Git or on paper. Leave out names, contact details, photos, patient information, and recordings. Summarize counts with denominators and record skipped answers separately. Treat findings as observations about the tested build.
