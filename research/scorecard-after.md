# Scorecard after features A and B (branch `features/collection-points`)

My judgement from running the app locally, not the judges'. Nothing below has been tested or deployed by the team.

1. **Idea and impact: 4.** Now covers both halves of the brief: collection-point stock, volunteer pickup claims with a real race, and the shelter need change. Weak: invented data, one delivery run, and the research found no credible source quantifying double pickups, so the pitch must stay a design claim.
2. **Built on AWS: depends on the teammates.** The code is Lambda- and DynamoDB-shaped (transactions, conditional writes, `TransactGetItems`), with three new routes and an IAM list in `HANDOFF.md`. It scores only if deployed and shown in the video.
3. **Design and usability: 4.** A title line says who it helps and what it does; plain-language states and messages; names in one imaginary place; works at 390 px; keyboard focus, labelled controls, live feedback region. Text colour pairs computed at 6.0:1 or better (WCAG AA is 4.5:1); not checked with a screen reader; the sticky message bar can cover content on phones; the web app only talks to the local server.
4. **Execution: 4.** Races, repeats, no-room and unknown-volunteer cases ran as expected locally; 8 consecutive 24-claim stress runs kept every check green with no 503s; `test_claim.py` still passes. Weak: no automated tests for the new code (the team owns that, see `TEST_HANDOFF.md`); one machine, Python 3.11 and DynamoDB Local only.
5. **Demo video: not made.** `demo/script.md` and `demo/shotlist.md` are drafts (2:30 target) with the AWS beat left to the team.

Still weak: AWS deployment and JWT unverified; AI-tool disclosure and public-repo steps are the team's; repo history is two commits on Dec 18 plus this branch's commits, so small real commits through the window matter (see `research/rules.md`).
