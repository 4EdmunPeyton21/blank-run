# HANDOFF: features for the AWS side

Status of everything below: **implemented and run locally (DynamoDB Local), not tested or deployed by the team.** The three new Lambda handlers were also called directly with fake JWT events against DynamoDB Local (200/401/403/404/409 paths seen); API Gateway, the authorizer and IAM were not involved.
Nothing in `template.yaml`, `amplify.yml`, `.github/` or `samconfig.toml` was changed. The snippet below is a proposal only.

Branch: `features/collection-points`. No new AWS services, no new tables, no new indexes. Same `pk`-only table.

## Files changed
New: `src/common.py`, `src/pickup.py`, `src/board.py`, `src/dispatch.py`, `src/seed.py`, `HANDOFF.md`, `TEST_HANDOFF.md`, `DECISIONS.md`, `STATUS.md`, `PLAN.md`, `demo/`, `research/`.
New also: `src/__init__.py`. Changed: `src/handler.py` (shelter claim now also appends one ledger entry; 1 import line), `demo.py` (now a thin adapter over `src/`), `web/index.html`, `web/app.js`, `web/style.css`, `README.md`.
Untouched: `template.yaml`, `test_claim.py` (still passes against DynamoDB Local on port 18000).

Every module imports its siblings by bare name (`from common import ...`). Deploy the whole `src/` folder (as `CodeUri: src/` already does). `src/__init__.py` puts `src/` on `sys.path` so `import src.pickup` etc. also works in tests and the demo.

## Feature A: collection points and pickup claims

Volunteers claim bundles at collection points. Two volunteers on one bundle: one gets 200, the other 409.

### Routes (all behind the existing JWT authorizer; identity = JWT `sub`)
| Method + path | Lambda handler | Who may call | Body | Responses |
| --- | --- | --- | --- | --- |
| `POST /bundles/{bundleId}/claim` | `pickup.pickup_handler` | a volunteer (an item `VOL#<sub>` must exist) | none | `200 {"message":"Confirmed"}` (also on a repeat by the winner); `409 {"message":"Already claimed","winner":"<sub>"}`; `409 {"message":"No room","room":n}`; `409 {"message":"Stock changed"}`; `403` not a volunteer; `404` no such bundle; `401` no sub; `503 {"message":"Please retry"}` after 8 conflict retries |
| `GET /board` | `board.board_handler` | any signed-in user | none | `200` board JSON (points, bundles, volunteers, shelters, ledger, checks); `404 {"message":"Not seeded"}` |
| `POST /runs/{runId}/request` | `dispatch.request_handler` | the shelter on the run's first stop | `{"needed": <int 0..onboard>}` | `200` message; `400` bad number; `404` no run; `409 "Request changed..."` (already changed, or caller is not that shelter); `401` |
| `POST /offers/{offerId}/claim` (existing) | `handler.lambda_handler` | an eligible shelter | none | unchanged: `200`/`409`/`404`/`503`/`401` |

Local only (do not expose): `POST /api/reset`, `POST /api/stress/<run>` in `demo.py`.
Local `demo.py` paths differ (`/api/pickup/<run>/<bundle>/<volunteer>`, `/api/reduce-request/<run>`, `/api/state`); they call the same `src/` functions.

### DynamoDB items (table `pk` String only)
- `META#current`: `run` (run id), `eligible` (list of shelter subs), `volunteers` (list of volunteer subs). Tells the board which keys to read.
- `POINT#<id>`: `name`, `donated`, `available`, `claimed`. Safe because: `available >= :q` is a condition of every claim, and `available`/`claimed` only change together.
- `BUNDLE#<id>`: `point`, `kind`, `quantity`, `history` (list), `winner` (absent until claimed). Safe because: claim has `attribute_not_exists(winner) AND quantity = :q`.
- `VOL#<sub>`: `name`, `capacity`, `room`, `picked`, `pickups` (list). Safe because: `room >= :q` (DynamoDB conditions cannot do arithmetic, so remaining room is stored, not derived).
- Existing `RUN#<run>`, `OFFER#<run>`, `DEMAND#<sub>` unchanged, plus on `RUN#`: `volunteer`, `eligible` (string set), `names` (map), `history` (list).
- Pickup claim = one `TransactWriteItems` of 3 updates: bundle (winner + ledger entry), point (stock), volunteer (room, picked, pickups). All succeed or none.
- Retry: the handler re-reads and loops on `TransactionConflictException` / cancellations that are not stock or room, with jittered backoff. A repeat by the winner returns 200 without a second write.

### IAM actions the Lambdas need (on the table ARN)
`dynamodb:GetItem` (also covers `TransactGetItems`), `dynamodb:UpdateItem`, `dynamodb:PutItem` (the request change writes the offer with a `Put` inside its transaction; the seed script uses `PutItem` too). No `ConditionCheckItem`, `Scan`, `Query` or `BatchGetItem` is used. The current template grants only GetItem and UpdateItem, so **PutItem must be added**.

### Environment variables
`TABLE_NAME` (already set). `DYNAMODB_ENDPOINT` only for local use; leave unset in AWS.

### Proposed `template.yaml` additions (not applied)
```yaml
  PickupClaim:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.12
      Handler: pickup.pickup_handler
      CodeUri: src/
      Timeout: 15
      Environment: {Variables: {TABLE_NAME: !Ref Ledger}}
      Policies:
        - Statement:
            - {Effect: Allow, Action: [dynamodb:GetItem, dynamodb:UpdateItem], Resource: !GetAtt Ledger.Arn}
      Events:
        Claim: {Type: HttpApi, Properties: {ApiId: !Ref Api, Path: '/bundles/{bundleId}/claim', Method: POST}}
  Board:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.12
      Handler: board.board_handler
      CodeUri: src/
      Timeout: 10
      Environment: {Variables: {TABLE_NAME: !Ref Ledger}}
      Policies:
        - Statement:
            - {Effect: Allow, Action: [dynamodb:GetItem], Resource: !GetAtt Ledger.Arn}
      Events:
        Read: {Type: HttpApi, Properties: {ApiId: !Ref Api, Path: /board, Method: GET}}
  ChangeRequest:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.12
      Handler: dispatch.request_handler
      CodeUri: src/
      Timeout: 15
      Environment: {Variables: {TABLE_NAME: !Ref Ledger}}
      Policies:
        - Statement:
            - {Effect: Allow, Action: [dynamodb:GetItem, dynamodb:UpdateItem, dynamodb:PutItem], Resource: !GetAtt Ledger.Arn}
      Events:
        Change: {Type: HttpApi, Properties: {ApiId: !Ref Api, Path: '/runs/{runId}/request', Method: POST}}
```
The existing `Claim` function's `dynamodb:UpdateItem` already covers the shelter claim (it also writes the ledger entry in the same update). CORS (browser calls from Amplify to the API) is yours to configure.
The web app today calls the local paths. To run it on Amplify, the `fetch` URLs in `web/app.js` need an API base URL and an `Authorization` header; that wiring is yours and not done.

### Seed data and loading
`src/seed.py` holds the illustrative data (invented names). Load into any table (local or AWS, using your own credentials from the default boto3 chain):
```
python src/seed.py --table <table> [--endpoint http://127.0.0.1:8000] [--region <r>] \
  --sub A=<shelter A sub> --sub B=<shelter B sub> --sub C=<shelter C sub> \
  --vol priya=<sub> --vol arjun=<sub> --vol meera=<sub> --vol kabir=<sub> --vol sana=<sub>
```
It writes all 19 items in one transaction. Re-running overwrites them with the starting state (a reset). Without `--sub`/`--vol`, ids stay as local demo names.

### Identities to roles
- Volunteer: the JWT `sub` has a `VOL#<sub>` item. Otherwise `403`.
- Shelter: the `sub` is on the offer's `eligible` set (claim) or equals the run's first stop shelter (request change).
- Board: any signed-in user. The local demo takes identity from the URL, guarded only by the `X-Dispatch-Demo: 1` header, and only on 127.0.0.1.

### Request volume
`GET /board` = 1 `GetItem` + 1 `TransactGetItems` of ~19 items (transactional reads cost 2x). The UI polls every 2 s per open tab and pauses when the tab is hidden (was 1 s). Ten open tabs is about 5 board reads per second. If that is a concern, raise the interval in `poll()` in `web/app.js`.

### Known limits
- The board reads a fixed key set (3 points, 7 bundles) plus the ones listed in `META#current`. Adding a point or bundle means adding the item and re-seeding `META`; there is no scan or listing.
- Ledger entries live in the `history` list of the item they describe (bundle or run), so there is no hot ledger item. A list item is capped at 400 KB; fine for a demo, not for a year of traffic. Timestamps come from the Lambda clock, so order across items is approximate.
- `GET /board` returns every volunteer's id, which is their JWT `sub` once seeded with `--vol`. Any signed-in user can read it.
- `409` on a request change does not tell "not your shelter" from "already changed".
