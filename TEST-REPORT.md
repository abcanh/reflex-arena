# Test report — v1.2

Executed 2026-12-03 using Python Playwright and Chromium. All 48 checks passed, exit codes 0. Test harness uses deterministic random numbers, simulated time and localStorage stub. CSV and JSON were downloaded and parsed through browser events. Physical mobile devices, real storage persistence and other browser engines are not covered.

## Results
- test_game.py: 16/16.
- test_tournament.py: 15/15.
- test_v12.py: 17/17.

## v1.2 checks
PASS: 320px viewport has no horizontal overflow
PASS: Invalid date rejected on load
PASS: JSON download filename
PASS: JSON only tournament rows sorted by score
PASS: JSON dates ISO UTC
PASS: CSV download filename
PASS: CSV commas and quotes escaped
PASS: CSV spreadsheet formula neutralized
PASS: Practice selection locked during run
PASS: Practice completion does not add leaderboard row
PASS: Practice selection unlocked after completion
PASS: Memory practice does not save
PASS: Precision practice does not save
PASS: Tournament cannot enter practice
PASS: Ranked play still records score
PASS: Empty export handled without download
PASS: No JavaScript errors

The three test scripts are included in this branch; full logs are also included in the local v1.2 ZIP release package. The tested index.html has Git blob SHA fd5f8077a1be6a8d583fc71adea60eb902b3ecc0.
