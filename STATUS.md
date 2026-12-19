# Status

As of Sat Dec 19, about 21:45 IST. About 26 hours to the deadline (midnight IST, Sun Dec 20; the rules are ambiguous between 23:59 Dec 20 and 00:00 Dec 21, so treat 23:59).

Done (implemented and run locally, not tested or deployed by the team):
- Research notes in `research/` (rules, past winners, domain, alternatives).
- Feature A: collection points and pickup claims (`src/pickup.py`, UI).
- Feature B: ledger entries, conservation checks, "fire many claims at once" (`src/board.py`, UI).
- `request` logic moved into `src/dispatch.py`; `demo.py` is now a thin adapter.
- `HANDOFF.md`, `TEST_HANDOFF.md`, `DECISIONS.md`, `PLAN.md`.

Also done: UI polish (phone header, sticky bar), README sections, `WRITEUP.md` draft, demo script and shotlist, `research/scorecard-after.md`.
Not done: screen-reader check (text contrast ratios were computed, all above 6:1); wiring the web app to a deployed API; an AWS-docs data-model research note (the design uses standard transaction/condition patterns I already knew); `PLAN.md` was written after building, from the plan approved in chat.
Next: wait for teammates' feedback; fix issues they report. Branch `features/collection-points` is local only (not pushed).
Feature freeze target: about 12:00 IST Sun Dec 20.
