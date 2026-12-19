# TEST_HANDOFF: scenarios for the team to test

These are scenarios, not tests. Nobody on the feature side has written or run automated tests for them beyond a manual local walk-through (HTTP calls against `python demo.py`). Start state for all scenarios is the seed in `src/seed.py` (`python src/seed.py ...` or the demo's "Restart demo").

Seed facts: volunteers Priya (van full: room 0, carrying 10), Arjun and Meera (room 12), Kabir and Sana (room 8). Open bundles: b1 8 blankets and b2 4 jackets (Northgate), b3 6, b4 5 blankets and b5 3 jackets (Sector Nine), b6 10 blankets (Metro Gate). Donated total 46 = 36 on shelves + 10 carried by Priya.

## Invariants (must hold after every scenario, including failed and racing ones)
1. Per point: `donated = available + claimed`.
2. Per point: `available` = sum of open bundle quantities; `claimed` = sum of claimed bundle quantities.
3. Per volunteer: `capacity = room + picked`; `picked` = sum of `pickups`; `pickups` = the bundles whose `winner` is them.
4. Run: `onboard = sum(stops) + surplus`, and onboard = the driver's `picked`.
5. Total donated = total available + total picked.
6. A bundle has at most one winner; an offer has at most one winner. No negative `available`, `room`, `unmet`, `surplus`.
`GET /board` (local: `/api/state`) returns these as `checks`; all must be `ok: true`. Also verify them directly from the items.

## A. Pickup claims (`POST /bundles/{id}/claim`)
| # | Scenario | Expected status | Expected final state |
| --- | --- | --- | --- |
| A1 | Arjun claims b1 | 200 Confirmed | b1.winner=arjun; Northgate available 12->4, claimed 10->18; Arjun room 12->4, picked 8; one `pickup_claimed` entry on b1 |
| A2 | Arjun claims b1 twice (retry) | 200, 200 | Same as A1; no second pickup, no second ledger entry |
| A3 | Arjun and Meera claim b1 at the same instant (repeat 50 times) | exactly one 200, one 409 `Already claimed` with `winner` = the 200 caller | Winner holds b1; loser's room unchanged; invariants hold |
| A4 | Loser retries after A3 | 409 again | No change |
| A5 | Priya (room 0) claims b1 | 409 `No room`, `room: 0` | No change |
| A6 | Kabir (room 8) claims b6 (10) | 409 `No room` | No change; b6 still open |
| A7 | Sana (room 8) claims b1 (8): exact fit | 200 | Sana room 0 |
| A8 | Unknown sub / no `VOL#` item claims b3 | 403 | No change |
| A9 | Claim `b99` | 404 | No change |
| A10 | No JWT `sub` | 401 | No change |
| A11 | Same volunteer claims b1, b3 and b4 in parallel with room for only two | two 200, one 409 `No room`, in either order | room never negative; invariants hold |
| A12 | 4 volunteers x all open bundles at once (local stress: 24 claims) | each open bundle has at most one 200; the rest 409; 503 is allowed but should be rare | invariants hold; count of 200s = number of claimed bundles |
| A13 | Stock edited under a claim (set point `available` lower than bundle quantity, then claim) | 409 `Stock changed` | No change |

## B. Shelter side (existing claim + new request change)
| # | Scenario | Expected status | Expected final state |
| --- | --- | --- | --- |
| B1 | Shelter A sets need to 3 (`POST /runs/{run}/request {"needed":3}`) | 200 | A's stop = 3; surplus 7; offer of 7 exists for B and C; one `request_changed` entry |
| B2 | A sets need again | 409 | No change |
| B3 | A sets need to -1, 11, 2.5, "3", true, missing body | 400 | No change |
| B4 | A sets need to 10 (no change) | 200 | No offer created |
| B5 | A sets need to 0 | 200 | stop quantity 0 (hidden on the board); offer of 10 |
| B6 | B and C claim the offer at once (existing `test_claim.py` covers a version of this) | one 200, one 409 `Already claimed` | winner's stop appended; surplus 0; winner's `unmet` reduced; one `surplus_claimed` entry |
| B7 | Winner retries | 200 | No second stop |
| B8 | A changes its need while B and C are claiming a previous offer (not possible: offer exists, so the change is rejected) | change gets 409 | Offer unchanged |
| B9 | Non-first-stop shelter calls request | 409 | No change |
| B10 | Claim by a shelter not in `eligible` | 404 | No change |
| B11 | Demand lower than the offer (set `DEMAND#B.unmet` to 3, offer 7) | 409 `Demand or surplus changed` | No change |

## C. Board
- C1: `GET /board` right after seeding returns 200 and every check `ok`.
- C2: `GET /board` before seeding returns 404 `Not seeded`.
- C3: while A3 and A12 run, poll `GET /board` in a loop: every response must have every check `ok` (reads are one consistent snapshot).
- C4: re-seed while polling: responses are either the old complete state or the new one, never a mixture.
- C5: ledger entries on the board are newest first, at most 40.

## D. Whole story (what the video shows)
Reset; Arjun and Meera race for b1 (one wins); A reduces its need 10 -> 3; B and C race for the 7-blanket offer (one wins); stress button. Checks stay green throughout.

## E. Cloud-only things the feature side cannot verify
JWT `sub` reaching the handlers; Cognito subs matching seeded `VOL#`/`DEMAND#` ids; CORS; the IAM list in HANDOFF.md being sufficient (especially `PutItem` for the request change); Lambda cold-start effect on the 15 s timeout; throttling at the polling volume.
