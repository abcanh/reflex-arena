# Reflex Arena — v1.1

An original, offline-capable browser mini game for esports events. Three standalone challenges: reflex, visual memory and target precision, plus a three-stage Tournament. No external assets, accounts, servers or paid APIs are needed to play.

## Play
Open `index.html` in a recent browser, or serve the directory using `python -m http.server 8000` and open `http://localhost:8000/`. For persistent leaderboard storage use a regular HTTP origin; storage availability for direct file opening varies by browser. Enter a player name, choose a mode and start. Scores are stored locally per browser/device, not server verified.

- Reflex: five signals, wait for GO. Click or use Enter/Space. Points = max(0, 1000 − reaction time in ms); false starts and timeouts earn zero.
- Memory: four sequences of lengths 3–6. Click tiles or press 1–4. Each correct tile earns 100 points; a complete sequence earns a 200-point bonus.
- Precision: click/tap targets for 20 seconds; each hit earns 100 points and misses subtract 50. Displayed total is floored at zero.

- Tournament: play all three challenges sequentially. Each contributes `min(1000, round(raw score × 1000 / reference))`, with references of 5000 (Reflex), 2600 (Memory), and 2000 (Precision). The maximum aggregate is 3000. Precision reaches its cap at 20 net hits (with no misses). Only completed tournaments enter the separate leaderboard. Equal caps do not establish equal difficulty; the references are provisional. Reset or changing modes cancels the incomplete run.

## Development and verification
Single HTML file (inline CSS and JavaScript). Run `python test_game.py` with Python Playwright and Chromium installed (`pip install playwright`; `python -m playwright install chromium` or set `CHROMIUM_PATH` to a local Chromium binary). The test harness loads the page directly into Chromium with a deterministic random seed and simulated browser storage because the original test environment blocked file and local HTTP navigation. Also run `python test_tournament.py` for tournament tests. See `test-results.txt` for 31 passing checks (16 original plus 15 tournament). The local release package includes a screenshot from the deterministic test harness, not a human gameplay record. Fullscreen, real-browser storage across navigation, cross-browser and physical touch device tests remain to be verified. The source has been published to the participant's GitHub repository. GitHub Pages deployment and contest submission have not been verified.

## Hackathon readiness
This is a playable prototype, not a completed submission. JetBrains usage has NOT been performed or verified. The participant should check the official contest rules, use the required JetBrains tool to develop or significantly improve the project as required, record evidence of actual usage, verify eligibility and required licensing, run manual tests on their device, and prepare a real demo video. Do not claim unperformed work. The participant controls registration, publication and submission.
