# Blanket Run

Blanket Run helps winter donation volunteers reassign blankets when a shelter changes its request after pickup. A shelter can offer the surplus to others along a volunteer’s delivery run. When another shelter claims the bundle, the dispatch board updates the volunteer’s itinerary and records where every blanket is going.

Built for the [Winter Hacks Blanket Run challenge](https://www.wemakedevs.org/aws/winter).

## A delivery from pickup to handoff

Priya has picked up 10 blankets for Shelter A. While she is on the way, A learns it only needs three. Here is what the dispatch board shows if Shelter C claims the surplus.

| Moment | Priya’s itinerary | Unassigned | On board |
| --- | --- | ---: | ---: |
| After pickup | 10 for A | 0 | 10 |
| A updates its request | 3 for A | 7 | 10 |
| C claims the offer | 3 for A, then 7 for C | 0 | 10 |
| Priya confirms delivery at A | 3 delivered, 7 for C | 0 | 7 |
| Priya confirms delivery at C | 10 delivered | 0 | 0 |

Select **Confirm delivery** beside each stop on Priya’s route after handing over the full quantity. Each confirmation frees vehicle space and records the handoff once, even if the request is retried. Unassigned blankets stay on board until another shelter claims them and Priya confirms delivery.

## Run the dispatch board locally

You need Python 3.12, boto3, and Java. The demo has been tested with JDK 21. It runs on your computer with an in-memory DynamoDB Local database and requires no AWS account.

From the project directory, run this **one-time setup** in PowerShell:

```powershell
python -m pip install boto3
New-Item -ItemType Directory -Force .local | Out-Null
curl.exe -fsSL https://s3.us-west-2.amazonaws.com/dynamodb-local/dynamodb_local_latest.zip -o .local/dynamodb.zip
Expand-Archive .local/dynamodb.zip .local/dynamodb -Force
```

Make sure `java -version` works, or set `JAVA_HOME` to your JDK directory. Then start the board and its database together:

```powershell
python demo.py
```

Open the [local dispatch board](http://127.0.0.1:8765). To use a different port, run `python demo.py --port 8766` and open the address printed in the terminal. Press Ctrl+C to stop the server.

## Try the simultaneous claim

1. In **2 · Delivery to shelters**, on the first shelter card (Kalindi Gali Night Shelter, "Shelter A"), enter `3` under **Blankets needed** and select **Update request**. Its route stop changes to three blankets.
2. Look at the other two shelter cards. Each gets an in-app notice for the same seven-blanket bundle. In the demo, both shelters are eligible and each can accept up to 10. Open boards check for updates every two seconds.
3. Select **Try both at once**. The browser sends two competing requests. One shelter sees **Confirmed**, the other sees **Already claimed**, and Priya’s route gains one stop. You can also use either shelter’s **Claim offer** button individually.
4. Select **Restart demo** to restore the initial delivery for all open tabs. Try entering `0` to offer all 10 blankets and remove A’s stop, or `10` to keep the full delivery assigned to A.

## How the claim stays consistent

The board, the offer, and the volunteer’s itinerary share a DynamoDB table. When A reduces its request, the local server updates A’s allocation and creates the surplus offer in one transaction. The claim itself is a second transaction, shared by the local demo and the AWS Lambda handler.

| Record | Condition at claim time | Change on success |
| --- | --- | --- |
| Offer | The bundle is still open for this shelter, quantity, and run | Record the winning shelter |
| Shelter demand | The shelter still needs at least this many blankets | Reduce its outstanding need |
| Delivery run | Enough unassigned blankets remain on board | Reserve the quantity and append the shelter’s stop |

DynamoDB commits all three changes together. Even when two browsers see an open offer, only one transaction can record the winner. If the winning shelter retries after losing its connection, it receives the original confirmation without adding a second stop. See the [claim implementation](src/handler.py).

## Collection points and pickup claims

Blanket Run also covers the first half of the journey. Three collection points (invented names) hold bundles of blankets and jackets. Volunteers claim a bundle to pick up; each has a vehicle with limited room. Pick a volunteer in **Acting as volunteer** and select **Claim**, or select **Two volunteers, same bundle** to send two claims at the same moment. One volunteer is confirmed. The other is told who got it first and which open bundle still fits their vehicle.

How it stays consistent: a pickup claim is one DynamoDB transaction with three conditional updates: the bundle has no winner yet, the collection point still has the stock, and the volunteer's vehicle has room. If any condition fails, nothing changes. A repeat claim by the winner returns the first confirmation. The code is in [`src/pickup.py`](src/pickup.py).

## Is every item accounted for?

Every change (pickup claimed, request changed, surplus claimed) writes a ledger entry in the same transaction, on the item it changes. The bar at the top of the board checks, from one consistent read of the table, that:

- each collection point: donated = on the shelf + claimed
- shelf counts match the open bundles
- each volunteer: capacity = room left + carrying
- the delivery van: on board = pending stops + unassigned
- donated items = items on shelves + items in vehicles + delivered items

Select **Fire N claims at once** to send every volunteer's claim for every open bundle in the same moment. Some are confirmed, the rest are turned away, and the checks stay green. The checks are in [`src/board.py`](src/board.py). The stress button exists only in the local demo.

Status of these features: implemented and run locally, not yet tested or deployed by the team. Their API routes, data model and proposed infrastructure are in [HANDOFF.md](HANDOFF.md); test scenarios are in [TEST_HANDOFF.md](TEST_HANDOFF.md).

## Limitations

- All data is invented and illustrative. Nothing here is based on a real shelter, collection point or volunteer.
- One run and one delivery van are modelled. Priya's van is already full and en route; the other volunteers can claim pickups but do not get delivery routes of their own.
- Only the first shelter can lower its request, once per run.
- The ledger is a list on each item, ordered by the Lambda clock, so order across items is approximate. It is sized for a demo.
- The board reads a fixed set of collection points and bundles. Adding more means adding items and re-seeding.
- The hosted board uses fictional demo roles. Each browser session gets its own sample inventory and route.
- No AI features. Built with AI coding assistance (Claude Code); the team lists its AI tools in the writeup.

## Deploy the full demo on AWS

The [demo stack](template-demo.yaml) serves the dispatch board and its API from one public HTTPS URL. API Gateway forwards requests to Lambda, and DynamoDB stores each browser session's inventory and route separately. Sessions expire after 24 hours, and DynamoDB TTL removes expired records.

From the repository root in AWS CloudShell, stage the runtime files and deploy to Mumbai:

```bash
package=.aws-sam/demo-package
mkdir -p "$package/src" "$package/web"
cp cloud_demo.py demo.py "$package/"
cp src/*.py "$package/src/"
cp web/index.html web/app.js web/style.css "$package/web/"
bash deploy-demo.sh ap-south-1
```

The [deployment script](deploy-demo.sh) uploads the Lambda package to a private S3 bucket, updates the `blanket-run-demo` stack, and prints the public URL. It uses the signed-in CloudShell identity to create or update the required CloudFormation, S3, Lambda, API Gateway, DynamoDB, and IAM resources.

## Run the integration test

The automated test invokes the Lambda handler for two shelters concurrently. It uses a separate DynamoDB Local instance on port `18000`. After completing the one-time setup, start that instance in one PowerShell terminal:

```powershell
java '-Djava.library.path=.local/dynamodb/DynamoDBLocal_lib' -jar .local/dynamodb/DynamoDBLocal.jar -inMemory -sharedDb -port 18000 -disableTelemetry
```

From the project directory in a second terminal, run:

```powershell
python -m unittest discover -v
```

The [claim and delivery tests](test_claim.py) check the simultaneous claim, confirmation retries, and inventory totals. The [cloud demo test](test_cloud_demo.py) checks session isolation, a reset, and both handoffs through API Gateway-style requests against DynamoDB Local.

## Standalone AWS claim API

The [standalone SAM template](template.yaml) defines a JWT-protected claim endpoint with API Gateway, Lambda, and DynamoDB. Use the full demo stack above to host the dispatch board.

```http
POST /offers/{offerId}/claim
Authorization: Bearer <shelter-token>
```

The request body is empty. API Gateway validates the JWT, and Lambda uses its subject (`sub`) as the shelter ID. A successful claim returns `200 {"message":"Confirmed"}`. A competing shelter receives `409 {"message":"Already claimed"}`.

To deploy the claim API in your own account, configure AWS credentials and the AWS SAM CLI, then run:

```powershell
sam build
sam deploy --guided
```

Supply `JwtIssuer` and `JwtAudience` for your sign-in provider. Before calling the endpoint, seed an offer, a run, and shelter demand records using the integration test’s structure and your shelters’ actual JWT subjects. The dispatch flow and claim race have been exercised locally. Cloud deployment and JWT authentication still need an end-to-end check in the target account.
