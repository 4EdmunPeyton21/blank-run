"""HTTPS demo for the dispatch board using API Gateway and managed DynamoDB."""
import base64
import json
import os
import re
import time
from http.cookies import CookieError, SimpleCookie
from uuid import uuid4

import boto3

from demo import WEB, stress
from src.board import read_board
from src.common import N, S, respond
from src.dispatch import change_request, confirm_delivery
from src.handler import claim
from src.pickup import claim_pickup
from src.seed import load, seed_items

COOKIE = "blanket_run"
SESSION_SECONDS = 86400
ASSETS = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/style.css": ("style.css", "text/css")}


class DemoDatabase:
    """Supply a DynamoDB partition key for all records belonging to one demo."""

    def __init__(self, client, session, expires):
        self.client = client
        self.session = S(session)
        self.expires = N(expires)

    def get_item(self, *, Key, **options):
        return self.client.get_item(Key={**Key, "session": self.session}, **options)

    def transact_get_items(self, *, TransactItems):
        return self.client.transact_get_items(TransactItems=self.scoped(TransactItems))

    def transact_write_items(self, *, TransactItems):
        return self.client.transact_write_items(TransactItems=self.scoped(TransactItems))

    def scoped(self, transactions):
        result = []
        for transaction in transactions:
            action, fields = next(iter(transaction.items()))
            if action == "Put":
                fields = {**fields, "Item": {**fields["Item"], "session": self.session, "expiresAt": self.expires}}
            else:
                fields = {**fields, "Key": {**fields["Key"], "session": self.session}}
            result.append({action: fields})
        return result


def current_session(request, client, table):
    cookies = SimpleCookie()
    try:
        cookies.load("; ".join(request.get("cookies", [])))
    except CookieError:
        return None
    token = cookies[COOKIE].value if COOKIE in cookies else ""
    if not re.fullmatch(r"[0-9a-f]{32}", token):
        return None
    db = DemoDatabase(client, token, 0)
    meta = db.get_item(TableName=table, Key={"pk": S("META#current")}, ConsistentRead=True).get("Item")
    if not meta or int(meta["expiresAt"]["N"]) <= time.time():
        return None
    db.expires = meta["expiresAt"]
    return db, meta["run"]["S"]


def fresh_session(client, table):
    token = uuid4().hex
    db = DemoDatabase(client, token, int(time.time()) + SESSION_SECONDS)
    load(db, table, seed_items())
    response = {"statusCode": 200, "body": json.dumps(read_board(db, table))}
    response["cookies"] = [f"{COOKIE}={token}; Path=/; Max-Age={SESSION_SECONDS}; HttpOnly; Secure; SameSite=Strict"]
    return response


def run_action(request, db, table, run, parts):
    action, _, *args = parts
    if action == "stress" and not args:
        return {"statusCode": 200, "body": json.dumps(stress(db, table))}
    if action == "reduce-request" and not args:
        try:
            body = request.get("body") or ""
            if len(body) > 1024:
                raise ValueError
            if request.get("isBase64Encoded"):
                body = base64.b64decode(body, validate=True)
            needed = json.loads(body).get("needed")
        except (ValueError, AttributeError):
            return respond(400, "Enter the requested number of blankets.")
        return change_request(db, table, run, "A", needed)
    if action == "claim" and len(args) == 1 and args[0] in ("B", "C"):
        return claim(db, table, run, run + "#" + args[0])
    if action == "pickup" and len(args) == 2:
        return claim_pickup(db, table, *args)
    if action == "deliver" and len(args) == 2:
        try:
            index, quantity = map(int, args)
        except ValueError:
            return respond(400, "Invalid delivery stop.")
        return confirm_delivery(db, table, run, index, quantity, "priya")
    return respond(404, "Unknown action.")


def dispatch(request, client, table):
    method = request["requestContext"]["http"]["method"]
    path = request["rawPath"]
    if method == "GET" and path in ASSETS:
        name, mime = ASSETS[path]
        return {"statusCode": 200, "headers": {"content-type": f"{mime}; charset=utf-8"},
                "body": (WEB / name).read_text(encoding="utf-8")}
    if method == "GET" and path == "/api/state":
        session = current_session(request, client, table)
        if not session:
            return fresh_session(client, table)
        return {"statusCode": 200, "body": json.dumps(read_board(session[0], table))}
    if method != "POST" or not path.startswith("/api/"):
        return respond(404, "Page not found.")
    if request.get("headers", {}).get("x-dispatch-demo") != "1":
        return respond(403, "Open the dispatch board first.")
    session = current_session(request, client, table)
    if not session:
        return respond(409, "Demo session expired. Refresh the board.")
    if path == "/api/reset":
        return fresh_session(client, table)
    parts = path.removeprefix("/api/").split("/")
    if len(parts) < 2 or parts[1] != session[1]:
        return respond(409, "The demo restarted.")
    return run_action(request, session[0], table, session[1], parts)


def lambda_handler(event, context):
    result = dispatch(event, boto3.client("dynamodb"), os.environ["TABLE_NAME"])
    result.setdefault("headers", {}).setdefault("content-type", "application/json")
    result["headers"].update({"cache-control": "no-store", "x-content-type-options": "nosniff"})
    return result
