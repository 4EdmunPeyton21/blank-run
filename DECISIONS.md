# Decisions

- **Features chosen: A (collection points + pickup claims) and B (ledger + conservation check + stress button).** A closes the half of the brief the repo did not cover; B makes the hard problem visible in a video. Reason: highest effect on criteria 1, 4, 5 for the least risk; both reuse one transaction pattern. Candidate C (multi-volunteer smart offers) cut: needs a new data model and ranking logic, and the schedule has no slack.
- **Ledger = `history` list on the item each change touches** (bundle or run), appended inside the existing transaction. Reason: the table has only `pk`, so a separate ledger item would be a hot item (every claim would conflict) or need a Scan. Cost: no global ordering, 400 KB item cap.
- **Conservation checks computed from one `TransactGetItems` snapshot**, so a check can never fail just because a claim was half-visible.
- **Volunteer room stored as `room`, not derived.** DynamoDB condition expressions cannot do arithmetic.
- **Priya's van stays closed** (full, en route). Pickup claims are for the other volunteers. Reason: letting a pickup change an en-route run's load would touch the offer logic that already works. Priya stays on the board as the "van full" case.
- **"Next bundle" suggestion is computed in the browser** from the board, not by the server. Reason: the server would need to list bundles (no Scan, no index). The text is built after refreshing the board so it never suggests the bundle just taken.
- **Shelter A is the only shelter that can change its request** (as before). Names are illustrative.
- **Seed city:** unnamed, invented place names from `research/domain.md`; UI says "illustrative data". Reason: the research found no credible source for double pickups or wrong deliveries as documented problems in India, so the app is described as addressing them as a design goal, not as a statistic.
- **Polling 1 s -> 2 s and paused when the tab is hidden.** Push (Streams/WebSocket) was cut.
- **Imports:** `handler.py` adds its own folder to `sys.path` so `from src.handler import ...` (tests, demo) and Lambda (bare module names) both work, and `test_claim.py` needed no edit.
- **Python:** tested on Python 3.11 / JDK 23 here; template targets 3.12. No 3.12-only syntax is used.
