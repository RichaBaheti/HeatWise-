# HeatWise usability pilot

**Status** — Prepared for 3–5 volunteers. Sessions have yet to run. Allow 10–15 minutes per participant. Use a working local copy or an approved hosted URL. Include a phone and a larger screen across sessions where practical.

## Opening script

“We’re testing HeatWise. Taking part and answering questions are optional. You can skip a task or stop at any time. Please use the official dataset and the example neighborhood names supplied here. We’ll take short notes about where the app was clear or confusing. Please leave out your name, address, personal health information, and anything else that could identify you. Is it okay to begin?”

## Facilitator protocol

1. Start from a fresh app session on the official NYC dataset. Record the app version or commit and the broad screen type. Give the participant the tasks below, one at a time. Let them work independently first. If they ask for help, note the point of confusion before giving one small hint.
2. Ask them to search for **Astoria**. Have them identify one result and locate its HVI score. Ask them to compare **Astoria (Central)** and **Old Astoria-Hallets Point** and say which has the higher score.
3. Ask them to find the score on the map or its companion table and explain what a blank area might mean.
4. Ask them to download the filtered CSV and check whether it contains Astoria results. A volunteer may skip the download and explain where they would find it.
5. Offer the questionnaire below before explaining HVI. Thank the volunteer and summarize any corrections after the questionnaire. End the session without requesting contact information.

**Facilitator reference.** The default Astoria search returns four rows. Astoria (Central) has HVI 2 and Old Astoria-Hallets Point has HVI 3. An uncolored area within NYC may be filtered out or lack a published score. A higher HVI score indicates a higher relative vulnerability group. HVI is a historical neighborhood-level index. It does not provide a current air temperature, forecast, or individual risk estimate.

## Optional questionnaire

1. How easy was it to find and compare the two neighborhoods? Choose 1 (very difficult) through 5 (very easy), or skip.
2. In your own words, what does a score of 5 tell you about a neighborhood? Can HeatWise tell you its air temperature today?
3. What did an uncolored area on the map mean to you? You can answer “unsure.”
4. Which action, if any, was difficult on your screen: searching, comparing, reading the map or table, or downloading?
5. What one change would make HeatWise clearer or easier to use?

## What to record

Use an anonymous session code such as P01 and a local, access-limited notes file outside the Git repository. Keep the smallest set of observations needed to reproduce usability problems.

| Record | Format |
| --- | --- |
| Context | Session code, app revision, broad screen type (phone or larger screen) |
| Task outcomes | Completed independently, completed after a hint, incomplete, or skipped |
| Understanding | Correct, unclear, misconception, or skipped for HVI, live temperature and blank map areas |
| Friction | Feature, short paraphrase of what happened, and reproduction steps with sample data |
| Optional feedback | Ease score if given and a brief non-identifying suggestion |

Do not record names, emails, addresses, demographics, medical details, audio, video, or identifiable screenshots. Report counts with denominators and record skipped answers separately. With 3–5 volunteers, treat the results as usability observations for this build. Prioritize any misunderstanding of HVI or broken core task, then recurring friction. Keep only de-identified counts and fixes after the findings are summarized.

## Research summary

HeatWise is an interactive environmental data project that makes New York City’s historical Heat Vulnerability Index easier to explore. It combines NYC Health Department scores for 197 neighborhood tabulation areas with official City Planning boundaries. Users can search and compare neighborhoods, inspect a map and its numeric table, and export a filtered CSV with source dates. The project verified score agreement with the Health Department’s published indicator and boundary coverage for all 197 displayed areas. HVI describes relative vulnerability at the neighborhood level. Its historical inputs and geography limit what the scores can say about current conditions or any individual’s risk. A small volunteer usability pilot is prepared, with results pending.
