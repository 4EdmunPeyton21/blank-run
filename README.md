# Blanket Run

Blanket Run helps winter donation volunteers reassign blankets when a shelter changes its request after pickup. A shelter can offer the surplus to others along a volunteer’s delivery run. When another shelter claims the bundle, the dispatch board updates the volunteer’s itinerary and records where every blanket is going.

Built for the [Winter Hacks Blanket Run challenge](https://www.wemakedevs.org/aws/winter).

## A delivery in three moments

Priya has picked up 10 blankets for Shelter A. While she is on the way, A learns it only needs three. Here is what the dispatch board shows if Shelter C claims the surplus.

| Moment | Priya’s itinerary | Unassigned | On board |
| --- | --- | ---: | ---: |
| After pickup | 10 for A | 0 | 10 |
| A updates its request | 3 for A | 7 | 10 |
| C claims the offer | 3 for A, then 7 for C | 0 | 10 |

All 10 blankets stay in Priya’s vehicle throughout the demo. A claim reserves a delivery stop. The demo ends before physical handoff.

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

1. On **Shelter A**, enter `3` under **Blankets needed** and select **Update request**. Its route stop changes to three blankets.
2. Look at **Shelter B** and **Shelter C**. Each gets an in-app notice for the same seven-blanket bundle. In the demo, both shelters are eligible and each can accept up to 10. Open boards check for updates about once a second.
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

## Run the integration test

The automated test invokes the Lambda handler for two shelters concurrently. It uses a separate DynamoDB Local instance on port `18000`. After completing the one-time setup, start that instance in one PowerShell terminal:

```powershell
java '-Djava.library.path=.local/dynamodb/DynamoDBLocal_lib' -jar .local/dynamodb/DynamoDBLocal.jar -inMemory -sharedDb -port 18000 -disableTelemetry
```

From the project directory in a second terminal, run:

```powershell
python -m unittest -v test_claim
```

Expect one HTTP `200`, one `409`, and an `OK` test result. The test checks the winning shelter’s retry, both demand records, the onboard total, and the final itinerary. Either shelter can win. See the [integration test and sample records](test_claim.py).

## AWS claim API

The [SAM template](template.yaml) defines an API Gateway HTTP API, a Python Lambda function, and a DynamoDB table. The cloud resource defined here is the **claim endpoint**. The [local demo server](demo.py) hosts the [dispatch board](web/index.html), supplies demo identities, creates offers, and serves the shared state used for in-app notifications.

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
