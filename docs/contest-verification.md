# Self-Teacher verification

Checked December 13, 2026 (Asia/Kolkata). **Official page retrieved successfully: entries open. A preliminary entry email has been sent; acceptance and scoring are unconfirmed.**

Source: https://bennylabs.org/prizes/self-teacher/

Direct HTTPS returned HTTP 200; the web retrieval tool still failed. Earlier access failures were insufficient evidence about availability. A local HTML snapshot is retained outside the repository; SHA-256: `85e7f47d2b125684b861a9de3600978c3d65a3fdea6316a5cdd0a861c8b01710`.

## Coding agent pilot and From Zero update

[Results and reproduction](agent-pilot.md) cover two held-out more-itertools regressions repaired by a rule selected on one example. The new Benny Labs practice kit is available. Our first Tock student passed the size check but underperformed the frozen baseline. This supersedes earlier availability notes below.

## Verified rules summary

- Prestige, no cash award. Rules may change; arrival-day rules apply.
- Head Start: organizer-provided OLMo-2 1B; code and Tock; up to four hours. Score averages each subject's improvement over the better of untouched and coin-flip controls. Current record 24.1; record step 8 points.
- Head Start program: at most 64 KB; packed information below 4,500 bytes. No outside data/models, embedded solvers, internet, or exam leakage.
- From Zero: untrained entry at most 100 KB; only Tock checker feedback. Reach 75% with fewer questions; 24 hours on one standard GPU. Current median record 2.93 million questions. Coin-flip copy must remain at zero.
- Entry: email b@bennylabs.org, subject `Self-Teacher entry`, with files link, run instructions, leaderboard name/photo. Publication optional.

## Unresolved details

No deadline, country/age eligibility, precise GPU specification, or executable checker interface was located on the page. Public checker/example release remains described as forthcoming. Tock counts conflict: Head Start says 100 per edition, while From Zero refers to the same 200 programs. The later FAQ also retains older results. These need clarification before claiming compliance.

## Nachik assessment and next milestone

Historical v01/v02 experiments consume correct labels. The new [checker-only v03 milestone](checker-v03-results.md) implements accepted-proposal learning, frozen and matched-query coin-flip controls, and audited local synthetic results. It still lacks official Tock/code integration, an audited contest entry package, and official-environment evaluation. These are not contest scores. A fresh direct HTTP recheck found no checker/example download links; the page still describes their release as forthcoming.

Recommend investigating From Zero first because Nachik already studies small learners. Next: obtain the official checker/interface; isolate a feedback-only training API; add matched real-checker, coin-flip and untouched controls; preregister checker-query accounting and hidden evaluation; audit the entry size and absence of embedded task semantics. Do not invent a Tock interpreter from the page's description and call it official.

A preliminary entry email was sent successfully on December 13, 2026 under the entrant identity Nachik - amank1130. It disclosed that the prototype is not contest compliant and requested checker/interface access and eligibility clarification. Terminus Technologies was not mentioned in the email. No acceptance, eligibility determination, leaderboard placement, or official score has been confirmed.
