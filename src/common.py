"""Small helpers shared by the Lambda handlers and the local demo."""
import json
import time

from boto3.dynamodb.types import TypeDeserializer


def S(value):
    return {"S": value}


def N(value):
    return {"N": str(value)}


def respond(status, message, **extra):
    return {"statusCode": status, "body": json.dumps({"message": message, **extra})}


def event(kind, who, qty, ref=""):
    """One ledger entry. It is appended to the item it describes, inside the same transaction."""
    return {"M": {"t": N(int(time.time() * 1000)), "kind": S(kind), "who": S(who), "qty": N(qty), "ref": S(ref)}}


def plain(item):
    """Typed DynamoDB item -> plain dict (numbers become Decimal)."""
    decoder = TypeDeserializer()
    return {k: decoder.deserialize(v) for k, v in item.items()}


def subject(event_):
    claims = event_.get("requestContext", {}).get("authorizer", {}).get("jwt", {}).get("claims", {})
    return claims.get("sub")
