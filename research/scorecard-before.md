# Scorecard before the feature work (repo at commit f0c76a4)

Scores 1-5 from reading the code and running the local demo. These are my judgement, not the judges'.

1. **Idea and impact: 3.** A real, specific problem (shelter changes its need mid-route; surplus gets re-offered). But only one volunteer and three shelters; the brief's collection points and volunteer-vs-volunteer race are missing.
2. **Built on AWS: unknown, depends on the team.** The template defines one HTTP API, one Lambda and one DynamoDB table with a JWT authorizer, but the README says deployment and JWT were not yet checked end to end. Most of the logic (request change, state, reset) is not reachable through the template.
3. **Design and usability: 3.** Clean layout, works at 390 px, skip link and live regions present. Gaps: no line saying who it helps, no role switcher or names, no collection points, favicon 404, brand wraps on narrow screens.
4. **Execution: 3.** `test_claim.py` passes locally; the race and the idempotent retry work. One hard-coded scenario that can be played once per reset.
5. **Demo video: not made.** The story (need drops 10 -> 3, two shelters race) is clear but short on visible stock accuracy.

Baseline checks run on macOS: `python3 -m unittest test_claim` passed (1 test); `python3 demo.py` served the board at 127.0.0.1:8765.
