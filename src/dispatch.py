import json
import os

import boto3
from botocore.exceptions import ClientError

from common import N, S, event, respond, subject


def change_request(db, table, run, shelter, needed):
    """The shelter on the run's first stop lowers what it needs; the rest becomes one open offer."""
    route = db.get_item(TableName=table, Key={"pk": S("RUN#" + run)}, ConsistentRead=True).get("Item")
    if not route:
        return respond(404, "Delivery not found")
    load = int(route["onboard"]["N"])
    if type(needed) is not int or not 0 <= needed <= load:
        return respond(400, f"Enter a whole number from 0 to {load}.")
    surplus = load - needed
    updates = [{"Update": {
        "TableName": table, "Key": {"pk": S("RUN#" + run)},
        "UpdateExpression": "SET stops[0].quantity = :needed, surplus = :left, "
                            "history = list_append(if_not_exists(history, :none), :ev)",
        "ConditionExpression": "stops[0].shelter = :me AND stops[0].quantity = :load AND surplus = :zero",
        "ExpressionAttributeValues": {":needed": N(needed), ":left": N(surplus), ":load": N(load), ":zero": N(0),
                                      ":me": S(shelter), ":none": {"L": []},
                                      ":ev": {"L": [event("request_changed", shelter, needed, run)]}}}}]
    if surplus:
        updates.append({"Put": {
            "TableName": table, "ConditionExpression": "attribute_not_exists(pk)",
            "Item": {"pk": S("OFFER#" + run), "run": S("RUN#" + run), "quantity": N(surplus),
                     "eligible": {"SS": sorted(route["eligible"]["SS"])}}}})
    try:
        db.transact_write_items(TransactItems=updates)
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "TransactionCanceledException":
            raise
        return respond(409, "Request changed. Check the current delivery.")
    if not surplus:
        return respond(200, f"All {load} blankets stay with your shelter.")
    return respond(200, f"Request set to {needed}. {surplus} blankets are now open as a surplus offer.")


def request_handler(event_, context):
    shelter = subject(event_)
    if not shelter:
        return respond(401, "Sign in required")
    try:
        needed = json.loads(event_.get("body") or "{}").get("needed")
    except (ValueError, AttributeError):
        needed = None
    db = boto3.client("dynamodb", endpoint_url=os.getenv("DYNAMODB_ENDPOINT"))
    return change_request(db, os.environ["TABLE_NAME"], event_["pathParameters"]["runId"], shelter, needed)
