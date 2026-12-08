# HeatWise usability pilot

**Status** — Ready for 3–5 local volunteers. Volunteer sessions are pending. Allow 10–15 minutes per person.

## Set up on the facilitator’s Mac

From the HeatWise repository, launch the app using the existing Python environment. If this is a fresh setup, follow the repository README’s “Run locally” instructions first.

```bash
.venv/bin/python -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8766
```

Open http://127.0.0.1:8766 in a private browser window and leave the default **NYC official dataset** selected. Let the volunteer use this browser on your Mac. Participation requires no account, sign-in, upload, or online form. Keep the app bound to this Mac. For a narrow-screen check on the same device, use a narrow browser window.

Ask volunteers to use the example searches below. If they try the CSV download, have them open the app-generated file locally. Remove the test download after the session.

## Opening script

“We’re testing HeatWise. Taking part and answering questions are optional. You can skip a task or stop at any time. I’ll give you a few places to look up. We’ll take short notes about what was easy or confusing. Please use the examples and leave out any personal details. Is it okay to begin?”

## Facilitator protocol

1. Start on **Overview** with an empty search. Record the app revision and whether the browser window is narrow or wide. Read the next three tasks one at a time. Give the volunteer time to try each task. If they ask for help, note where they got stuck before giving a hint.
2. “Search for **Astoria** and find a neighborhood’s Heat Vulnerability Index score. The app calls it HVI. Use **Compare** to look at **Astoria (Central)** and **Old Astoria-Hallets Point**. Which has the higher score?”
3. “Open **Map** and find one of those scores. You can use the map or open **View mapped scores as a table**. What do you think a blank area could mean?”
4. “Go back to **Overview** and find **Download filtered CSV**. A CSV is a file you can open in a spreadsheet. If you choose to download it, check whether it contains Astoria.”
5. Offer the questionnaire below before explaining HVI. Thank the volunteer and summarize any corrections after the questionnaire. End the session without requesting contact information.

**Facilitator reference.** The default Astoria search returns four rows. Astoria (Central) has HVI 2 and Old Astoria-Hallets Point has HVI 3. An uncolored area within NYC may be filtered out or lack a published score. A higher HVI score indicates a higher relative vulnerability group. HVI is a historical neighborhood-level index. It does not provide a current air temperature, forecast, or individual risk estimate.

## Optional questionnaire

1. How easy was it to find and compare the two neighborhoods? Choose a number from 1 (very difficult) to 5 (very easy), or skip.
2. In your own words, what does a score of 5 tell you about a neighborhood? Can HeatWise tell you its air temperature today?
3. What did a blank area on the map mean to you? You can answer “unsure.”
4. Which part, if any, was hard to use? Think about searching, comparing, reading the map or table, and finding the download.
5. What one change would make HeatWise clearer or easier to use?

## What to record

Use a session code such as P01. Write short notes on paper or in a private local file outside the repository and any shared or synced folder. Keep the smallest set of observations needed to reproduce usability problems.

| Record | Format |
| --- | --- |
| Context | Session code, app revision, window size (narrow or wide) |
| Task outcomes | Completed independently, completed after a hint, incomplete, or skipped |
| Understanding | Correct, unclear, misconception, or skipped for HVI, live temperature and blank map areas |
| Friction | Feature, short paraphrase of what happened, and reproduction steps with sample data |
| Optional feedback | Ease score if given and a brief non-identifying suggestion |

Do not record names, emails, addresses, demographics, medical details, audio, video, or identifiable screenshots. Report counts with the total number of people who attempted each task and record skipped answers separately. With 3–5 volunteers, treat the results as usability observations for this build. Prioritize any misunderstanding of HVI or broken core task, then recurring friction. Keep only de-identified counts and fixes after the findings are summarized.

## Research summary

HeatWise is an interactive environmental data project that makes New York City’s historical Heat Vulnerability Index easier to explore. It combines NYC Health Department scores for 197 neighborhood tabulation areas with official City Planning boundaries. Users can search and compare neighborhoods, inspect a map and its numeric table, and export a filtered CSV with source dates. The project verified score agreement with the Health Department’s published indicator and boundary coverage for all 197 displayed areas. HVI describes relative vulnerability at the neighborhood level. Its historical inputs and geography limit what the scores can say about current conditions or any individual’s risk. A small volunteer usability pilot is prepared, with results pending.
