"""Local dispatch demo. Run python demo.py from the project directory."""
import argparse
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from uuid import uuid4

import boto3
from boto3.dynamodb.types import TypeDeserializer
from botocore.config import Config
from botocore.exceptions import ClientError

from src.handler import claim

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
TABLE = "DispatchDemo"
LOAD = 10
lock = threading.Lock()


def seed():
    global current
    with lock:
        run = uuid4().hex
        items = [
            {"pk": "RUN#" + run, "onboard": LOAD, "surplus": 0,
             "stops": [{"shelter": "A", "quantity": LOAD}]},
            *[{"pk": f"DEMAND#{run}#{s}", "unmet": LOAD} for s in "BC"],
        ]
        with ledger.batch_writer() as batch:
            for item in items:
                batch.put_item(Item=item)
        current = run


def reduce_request(run, needed):
    if type(needed) is not int or not 0 <= needed <= LOAD:
        return 400, f"Enter a whole number from 0 to {LOAD}."
    route_key = "RUN#" + run
    surplus = LOAD - needed
    updates = [
            {"Update": {"TableName": TABLE, "Key": {"pk": {"S": route_key}},
                        "UpdateExpression": "SET stops[0].quantity = :needed, surplus = :left",
                        "ConditionExpression": "stops[0].quantity = :load AND surplus = :zero",
                        "ExpressionAttributeValues": {":needed": {"N": str(needed)}, ":left": {"N": str(surplus)},
                                                      ":load": {"N": str(LOAD)}, ":zero": {"N": "0"}}}}
    ]
    if surplus:
        updates.append(
            {"Put": {"TableName": TABLE, "ConditionExpression": "attribute_not_exists(pk)",
                     "Item": {"pk": {"S": "OFFER#" + run}, "run": {"S": route_key},
                              "quantity": {"N": str(surplus)}, "eligible": {"SS": [run + "#B", run + "#C"]}}}}
        )
    try:
        db.transact_write_items(TransactItems=updates)
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "TransactionCanceledException":
            raise
        return 409, "Request changed. Check the current delivery."
    if not surplus:
        return 200, f"All {LOAD} blankets are assigned to Shelter A."
    return 200, f"Shelter A requested {needed}. A {surplus}-blanket offer is open for B and C."


def state():
    with lock:
        run = current
    keys = ["OFFER#" + run, "RUN#" + run]
    rows = db.transact_get_items(TransactItems=[
        {"Get": {"TableName": TABLE, "Key": {"pk": {"S": key}}}} for key in keys
    ])["Responses"]
    decoder = TypeDeserializer()
    offer, route = [decoder.deserialize({"M": row.get("Item", {})}) for row in rows]
    return {"id": run, "winner": offer.get("winner", "").split("#")[-1],
            "quantity": int(offer.get("quantity", 0)), "onboard": int(route["onboard"]),
            "needed": int(route["stops"][0]["quantity"]), "surplus": int(route["surplus"]), "stops": [
                {"shelter": stop["shelter"].split("#")[-1], "quantity": int(stop["quantity"])}
                for stop in route["stops"] if stop["quantity"]]}


class Dashboard(BaseHTTPRequestHandler):
    def send(self, status, data, content_type="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        files = {"/": ("index.html", "text/html; charset=utf-8"),
                 "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css")}
        if self.path in files:
            name, mime = files[self.path]
            return self.send(200, (WEB / name).read_bytes(), mime)
        if self.path == "/api/state":
            return self.send(200, state())
        self.send(404, {})

    def do_POST(self):
        # Demo role selection is available only on this loopback adapter.
        if self.headers.get("X-Dispatch-Demo") != "1":
            return self.send(403, {})
        parts = self.path.strip("/").split("/")
        if self.path == "/api/reset":
            seed()
            return self.send(200, state())
        if len(parts) == 3 and parts[:2] == ["api", "reduce-request"]:
            if parts[2] != current:
                return self.send(409, {"message": "The demo restarted."})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 512:
                    raise ValueError
                data = json.loads(self.rfile.read(length))
                needed = data.get("needed") if isinstance(data, dict) else None
            except (ValueError, UnicodeError):
                return self.send(400, {"message": "Enter the requested number of blankets."})
            status, message = reduce_request(parts[2], needed)
            return self.send(status, {"message": message})
        if len(parts) == 4 and parts[:2] == ["api", "claim"] and parts[3] in ("B", "C"):
            run, shelter = parts[2:]
            if run != current:
                return self.send(409, {"message": "The demo restarted."})
            result = claim(db, TABLE, run, run + "#" + shelter)
            return self.send(result["statusCode"], json.loads(result["body"]))
        self.send(404, {})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    jar = ROOT / ".local/dynamodb/DynamoDBLocal.jar"
    if not jar.exists():
        parser.error("Download DynamoDB Local using the README instructions first.")
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    java_home = os.getenv("JAVA_HOME")
    java = str(Path(java_home) / "bin/java") if java_home else shutil.which("java")
    with ThreadingHTTPServer(("127.0.0.1", args.port), Dashboard) as server:
        emulator = subprocess.Popen([java, "-Djava.library.path=DynamoDBLocal_lib", "-jar", jar.name,
                                     "-inMemory", "-sharedDb", "-port", str(port), "-disableTelemetry"],
                                    cwd=jar.parent)
        try:
            session = boto3.Session(aws_access_key_id="localtest", aws_secret_access_key="localtest",
                                    region_name="us-east-1")
            opts = dict(endpoint_url=f"http://127.0.0.1:{port}",
                        config=Config(connect_timeout=1, retries={"total_max_attempts": 1}))
            db = session.client("dynamodb", **opts)
            for _ in range(100):
                if emulator.poll() is not None:
                    raise RuntimeError("DynamoDB Local exited during startup")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=.2):
                        break
                except OSError:
                    time.sleep(.1)
            ledger = session.resource("dynamodb", **opts).create_table(
                TableName=TABLE, BillingMode="PAY_PER_REQUEST", KeySchema=[{"AttributeName":"pk","KeyType":"HASH"}],
                AttributeDefinitions=[{"AttributeName":"pk","AttributeType":"S"}])
            ledger.wait_until_exists()
            seed()
            print(f"Blanket Run: http://127.0.0.1:{args.port}", flush=True)
            server.serve_forever()
        finally:
            emulator.terminate()
            emulator.wait()
