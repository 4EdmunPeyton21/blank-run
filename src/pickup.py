import os
import random
import time

import boto3
from botocore.exceptions import ClientError

from common import N, S, event, respond, subject


def claim_pickup(db, table, bundle_id, volunteer):
    """A volunteer claims one bundle at a collection point. Exactly one volunteer can win it."""
    bundle_key = {"pk": S("BUNDLE#" + bundle_id)}
    vol_key = {"pk": S("VOL#" + volunteer)}
    for attempt in range(8):
        vol = db.get_item(TableName=table, Key=vol_key, ConsistentRead=True).get("Item")
        if not vol:
            return respond(403, "You are not registered as a volunteer")
        bundle = db.get_item(TableName=table, Key=bundle_key, ConsistentRead=True).get("Item")
        if not bundle:
            return respond(404, "Bundle not found")
        if "winner" in bundle:
            winner = bundle["winner"]["S"]
            if winner == volunteer:
                return respond(200, "Confirmed")
            return respond(409, "Already claimed", winner=winner)

        qty, point = bundle["quantity"], bundle["point"]["S"]
        pickup = {"M": {"bundle": S(bundle_id), "quantity": qty}}
        updates = [
            {"Key": bundle_key,
             "UpdateExpression": "SET winner = :v, history = list_append(if_not_exists(history, :none), :ev)",
             "ConditionExpression": "attribute_not_exists(winner) AND quantity = :q",
             "ExpressionAttributeValues": {":v": S(volunteer), ":q": qty, ":none": {"L": []},
                                           ":ev": {"L": [event("pickup_claimed", volunteer, qty["N"], bundle_id)]}}},
            {"Key": {"pk": S("POINT#" + point)},
             "UpdateExpression": "SET available = available - :q, claimed = claimed + :q",
             "ConditionExpression": "available >= :q", "ExpressionAttributeValues": {":q": qty}},
            {"Key": vol_key,
             "UpdateExpression": "SET room = room - :q, picked = picked + :q, pickups = list_append(pickups, :p)",
             "ConditionExpression": "room >= :q", "ExpressionAttributeValues": {":q": qty, ":p": {"L": [pickup]}}},
        ]
        try:
            db.transact_write_items(TransactItems=[{"Update": {"TableName": table, **u}} for u in updates])
            return respond(200, "Confirmed")
        except ClientError as exc:
            if exc.response["Error"]["Code"] not in {"TransactionCanceledException", "TransactionConflictException"}:
                raise
            failed = [r.get("Code") == "ConditionalCheckFailed" for r in exc.response.get("CancellationReasons", [])]
            failed += [False] * 3
            if not failed[0]:  # the bundle itself is fine, so stock or room is the problem
                if failed[1]:
                    return respond(409, "Stock changed")
                if failed[2]:
                    return respond(409, "No room", room=int(vol["room"]["N"]))
            time.sleep(random.uniform(0.01, 0.04) * (attempt + 1))
    return respond(503, "Please retry")


def pickup_handler(event_, context):
    volunteer = subject(event_)
    if not volunteer:
        return respond(401, "Sign in required")
    db = boto3.client("dynamodb", endpoint_url=os.getenv("DYNAMODB_ENDPOINT"))
    return claim_pickup(db, os.environ["TABLE_NAME"], event_["pathParameters"]["bundleId"], volunteer)
