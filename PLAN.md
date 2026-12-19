# Plan (approved Sat Dec 19, about 21:00 IST)

## Findings that shaped it
- The repo covered the shelter side only: one volunteer, one run, hard-coded shelters. No collection points, no stock per point, no second volunteer, so "two volunteers claim the same bundle" was missing. (Audit: confirmed.)
- Only `POST /offers/{id}/claim` existed in `template.yaml`; request change, state and reset lived only in `demo.py`. (Confirmed.)
- UI polled every second. (Confirmed.) Input checks on the request change were already sound (integer 0..10, one offer per run). (Lead was wrong.)
- Rules research (`research/rules.md`): public repo; video under 3 minutes on YouTube that shows AWS; AI tools must be listed in the writeup; commits must fit the event window; student verification per member; judges see only repo, video, writeup.

## Chosen features
| | Effect on criteria | Fits 3 min of video | Risk | Hours |
| --- | --- | --- | --- | --- |
| A Collection points + pickup claims | Idea, Execution, Design | Yes: a visible race | Low (same pattern as the shelter claim) | 5 |
| B Ledger + conservation check + stress button | Execution, Video | Yes: a green "accounted for" bar that stays green | Low-medium | 3 |
| C Multi-volunteer smart offers | Idea | Partly | High (new model, ranking) | 8+ |

A and B are built. C is cut.

## Cut list
C (ranking/multi-volunteer offers), push updates (Streams/WebSocket), Bedrock explanations, handoff codes, hold/expire/cascade, partial claims, maps. Reason: not enough time to do them as well as one working feature, and each needs infrastructure the team would have to deploy and test.

## Deployability
No new services, tables or indexes. Logic in `src/`; `demo.py` is an adapter. New routes and IAM are in `HANDOFF.md`.

## Schedule
Sat night: features A and B and handoff docs. Sun morning: polish and README sections. Freeze about 12:00 IST Sun. Docs and video material by about 15:00. Team submits about 21:00.

## Risks and fallbacks
- Deployment or JWT not working (teammates): the local demo and a screen recording still show the logic; AWS use must also be visible in the video.
- Stress button shows 503s in AWS (Lambda concurrency): the button is local only; the video can show the local run.
- Ledger list growth: demo-scale only; documented.
- Video over 3:00: script targets 2:30.
