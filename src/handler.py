import json
import os
import random
import sys
import time

import boto3
from botocore.exceptions import ClientError

sys.path.insert(0, os.path.dirname(__file__))  # lets `src.handler` and Lambda both find sibling modules
from common import event  # noqa: E402


def reply(status, message):
    return {"statusCode": status, "body": json.dumps({"message": message})}


def claim(db, table, offer_id, shelter):
    key = {"pk": {"S": f"OFFER#{offer_id}"}}
    for attempt in range(5):
        offer = db.get_item(TableName=table, Key=key, ConsistentRead=True).get("Item")
        if not offer or shelter not in offer["eligible"]["SS"]:
            return reply(404, "Offer unavailable")
        if offer.get("winner"):
            if offer["winner"]["S"] == shelter:
                return reply(200, "Confirmed")
            return reply(409, "Already claimed")

        qty, run = offer["quantity"], offer["run"]
        stop = {"M": {"shelter": {"S": shelter}, "quantity": qty}}
        updates = [
            {"Key": key, "UpdateExpression": "SET winner = :s",
             "ConditionExpression": "attribute_not_exists(winner) AND contains(eligible, :s) AND quantity = :q AND #run = :r",
             "ExpressionAttributeNames": {"#run": "run"},
             "ExpressionAttributeValues": {":s": {"S": shelter}, ":q": qty, ":r": run}},
            {"Key": {"pk": {"S": f"DEMAND#{shelter}"}},
             "UpdateExpression": "SET unmet = unmet - :q",
             "ConditionExpression": "unmet >= :q", "ExpressionAttributeValues": {":q": qty}},
            {"Key": {"pk": run},
             "UpdateExpression": "SET surplus = surplus - :q, stops = list_append(stops, :stop), "
                                 "history = list_append(if_not_exists(history, :none), :ev)",
             "ConditionExpression": "surplus >= :q",
             "ExpressionAttributeValues": {":q": qty, ":stop": {"L": [stop]}, ":none": {"L": []},
                                           ":ev": {"L": [event("surplus_claimed", shelter, qty["N"], offer_id)]}}},
        ]
        try:
            db.transact_write_items(TransactItems=[{"Update": {"TableName": table, **update}} for update in updates])
            return reply(200, "Confirmed")
        except ClientError as exc:
            code = exc.response["Error"]["Code"]
            if code not in {"TransactionCanceledException", "TransactionConflictException"}:
                raise
            reasons = exc.response.get("CancellationReasons", [])
            if any(r.get("Code") == "ConditionalCheckFailed" for r in reasons[1:]) and not (
                reasons and reasons[0].get("Code") == "ConditionalCheckFailed"
            ):
                return reply(409, "Demand or surplus changed")
            time.sleep(random.uniform(0.01, 0.04) * (attempt + 1))
    return reply(503, "Please retry")


def lambda_handler(event, context):
    claims = event.get("requestContext", {}).get("authorizer", {}).get("jwt", {}).get("claims", {})
    shelter = claims.get("sub")
    if not shelter:
        return reply(401, "Sign in required")
    db = boto3.client("dynamodb", endpoint_url=os.getenv("DYNAMODB_ENDPOINT"))
    return claim(db, os.environ["TABLE_NAME"], event["pathParameters"]["offerId"], shelter)
