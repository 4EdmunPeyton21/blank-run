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
        "ConditionExpression": "stops[0].shelter = :me AND stops[0].quantity = :load AND surplus = :zero "
                               "AND attribute_not_exists(stops[0].delivered) AND attribute_not_exists(stops[1])",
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


def confirm_delivery(db, table, run, index, quantity, volunteer):
    key = {"pk": S("RUN#" + run)}
    route = db.get_item(TableName=table, Key=key, ConsistentRead=True).get("Item")
    if not route:
        return respond(404, "Delivery not found")
    if route.get("volunteer") != S(volunteer):
        return respond(403, "Only the driver can confirm delivery")
    stops = route["stops"]["L"]
    if not 0 <= index < len(stops) or quantity <= 0:
        return respond(404, "Stop not found")
    stop = stops[index]["M"]
    qty = N(quantity)
    if stop["quantity"] != qty:
        return respond(409, "Stop quantity changed. Check the route.")
    if stop.get("delivered", {}).get("BOOL"):
        return respond(200, "Delivery already confirmed.")

    path = f"stops[{index}]"
    try:
        db.transact_write_items(TransactItems=[
            {"ConditionCheck": {"TableName": table, "Key": {"pk": S("META#current")},
                                "ConditionExpression": "#run = :run", "ExpressionAttributeNames": {"#run": "run"},
                                "ExpressionAttributeValues": {":run": S(run)}}},
            {"Update": {"TableName": table, "Key": key,
                        "UpdateExpression": f"SET {path}.delivered = :yes, onboard = onboard - :q, "
                                            "history = list_append(if_not_exists(history, :none), :ev)",
                        "ConditionExpression": f"attribute_not_exists({path}.delivered) AND {path}.quantity = :q "
                                               f"AND {path}.shelter = :s AND onboard >= :q AND volunteer = :v",
                        "ExpressionAttributeValues": {":yes": {"BOOL": True}, ":q": qty, ":s": stop["shelter"],
                                                      ":v": S(volunteer), ":none": {"L": []},
                                                      ":ev": {"L": [event("delivered", volunteer, quantity,
                                                                          stop["shelter"]["S"])]}}}},
            {"Update": {"TableName": table, "Key": {"pk": S("VOL#" + volunteer)},
                        "UpdateExpression": "SET room = room + :q, delivered = if_not_exists(delivered, :zero) + :q",
                        "ConditionExpression": "attribute_exists(picked)",
                        "ExpressionAttributeValues": {":q": qty, ":zero": N(0)}}},
        ])
    except ClientError as exc:
        if exc.response["Error"]["Code"] not in {"TransactionCanceledException", "TransactionConflictException"}:
            raise
        return respond(409, "Delivery changed. Check the route and try again.")
    return respond(200, f"Delivery confirmed for {quantity} {'blanket' if quantity == 1 else 'blankets'}.")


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
