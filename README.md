# Reflex Arena — v1.2

An original, offline-capable browser mini game for esports events. Three standalone challenges: reflex, visual memory and target precision, plus a three-stage Tournament. No external assets, accounts, servers or paid APIs are needed to play.

## Play
Open `index.html` in a recent browser, or serve the directory using `python -m http.server 8000` and open `http://localhost:8000/`. For persistent leaderboard storage use a regular HTTP origin; storage availability for direct file opening varies by browser. Enter a player name, choose a mode and start. Scores are stored locally per browser/device, not server verified.

- Reflex: five signals, wait for GO. Click or use Enter/Space. Points = max(0, 1000 − reaction time in ms); false starts and timeouts earn zero.
- Memory: four sequences of lengths 3–6. Click tiles or press 1–4. Each correct tile earns 100 points; a complete sequence earns a 200-point bonus.
- Precision: click/tap targets for 20 seconds; each hit earns 100 points and misses subtract 50. Displayed total is floored at zero.

- Tournament: play all three challenges sequentially. Each contributes `min(1000, round(raw score × 1000 / reference))`, with references of 5000 (Reflex), 2600 (Memory), and 2000 (Precision). The maximum aggregate is 3000. Precision reaches its cap at 20 net hits (with no misses). Only completed tournaments enter the separate leaderboard. Equal caps do not establish equal difficulty; the references are provisional. Reset or changing modes cancels the incomplete run.

## Practice and exports
Enable Practice mode before starting any standalone challenge to play without saving a score. Tournament remains ranked. Use Export Tournament CSV or JSON to download the locally stored top 10 completed tournament scores, sorted by score; timestamps use ISO UTC. CSV names that may be treated as spreadsheet formulas are prefixed with an apostrophe. Exports are local, not independently verified.

## Development and verification
Single HTML file (inline CSS and JavaScript). Install Python Playwright (pip install playwright) and Chromium (python -m playwright install chromium or set CHROMIUM_PATH). Run the three scripts included in the v1.2 release package: test_game.py, test_tournament.py, and test_v12.py. The tests use deterministic random numbers, a simulated clock and a storage stub. All 48 checks passed in Chromium, including actual CSV/JSON browser downloads. See TEST-REPORT.md. Real-device touch, fullscreen, cross-browser and real storage persistence remain unverified.

## Hackathon readiness
Version 1.1 was published to GitHub Pages and shown in the recorded demo; v1.2 is a subsequent update prepared separately. The participant confirmed use of WebStorm, but the v1.2 code and tests were prepared in ChatGPT, not in the local IDE. Verify the contest's eligibility and tool-use requirements before submission.

## License
MIT. See LICENSE.
