# HeatWise volunteer pilot for saved projects and progress reports

Recruit three to five volunteers. Start with one 20-minute session on the facilitator's computer. Use a fresh private browser window and a local app. Each task is optional. The facilitator records anonymous outcomes without creating accounts, recording the session, or collecting names. Real volunteer testing is pending.

## Set up

From the HeatWise directory, run the app in the configured environment.

```bash
.venv/bin/python -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8766
```

Open http://127.0.0.1:8766 in a private window. Use only made-up project and activity details during the exercise. Keep exercise downloads in a local folder and delete them after the session. Keep anonymous notes outside Git.

## Tasks

1. Find the Astoria (Central) neighborhood profile and explain what the heat vulnerability score describes.
2. Start a shade assessment plan and change its title. Use the planner to start an activity. Record a made-up walk through two locations, leave participant count blank, and save.
3. Rename the project and find the same activity under the new title in Community Impact. Explain what Unknown means.
4. In Project Planner, save the editable JSON and close the private window. Open a new private window and reopen the saved project. Check whether both the draft and activity are there.
5. Preview a progress report. Decide whether to include draft excerpts. Download the PDF and explain which details it includes and how its counts were verified.

## Anonymous notes

For each task, mark independent, needed a hint, incomplete, or skipped. Record the label or step where the volunteer hesitated. Record a session code, app revision, and desktop or narrow viewport. Avoid quotes that could identify someone. When summarizing, give the number who attempted each task and the number who needed a hint. Keep volunteer observations separate from engineering QA.

Ask which file they would use to edit later, which they would share with a community group, and what they would change first.
