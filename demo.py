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
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from src.handler import claim
from src.board import read_board
from src.dispatch import change_request, confirm_delivery
from src.pickup import claim_pickup
from src.seed import load, seed_items

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
TABLE = "DispatchDemo"
lock = threading.Lock()


def seed():
    global current
    with lock:
        items = seed_items()
        load(db, TABLE, items)
        current = items[0]["run"]


def stress(database, table):
    """Every volunteer except the one already en route claims every open bundle at the same moment."""
    board = read_board(database, table)
    tasks = [(b["id"], v["id"]) for p in board["points"] for b in p["bundles"] if not b["winner"]
             for v in board["volunteers"] if v["id"] != board["driver"]]
    barrier = threading.Barrier(len(tasks)) if tasks else None

    def fire(task):
        barrier.wait(timeout=10)
        return json.loads(claim_pickup(database, table, *task)["body"])["message"]

    with ThreadPoolExecutor(max_workers=max(len(tasks), 1)) as pool:
        outcomes = list(pool.map(fire, tasks))
    return {"fired": len(tasks), "confirmed": outcomes.count("Confirmed"),
            "declined": sum(o in ("Already claimed", "No room", "Stock changed") for o in outcomes),
            "retry": outcomes.count("Please retry")}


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
            return self.send(200, read_board(db, TABLE))
        self.send(404, {})

    def do_POST(self):
        # Demo role selection is available only on this loopback adapter.
        if self.headers.get("X-Dispatch-Demo") != "1":
            return self.send(403, {})
        parts = self.path.strip("/").split("/")
        if self.path == "/api/reset":
            seed()
            return self.send(200, read_board(db, TABLE))
        if len(parts) == 3 and parts[:2] == ["api", "stress"]:
            if parts[2] != current:
                return self.send(409, {"message": "The demo restarted."})
            return self.send(200, stress(db, TABLE))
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
            result = change_request(db, TABLE, parts[2], "A", needed)
            return self.send(result["statusCode"], json.loads(result["body"]))
        if len(parts) == 4 and parts[:2] == ["api", "claim"] and parts[3] in ("B", "C"):
            run, shelter = parts[2:]
            if run != current:
                return self.send(409, {"message": "The demo restarted."})
            result = claim(db, TABLE, run, run + "#" + shelter)
            return self.send(result["statusCode"], json.loads(result["body"]))
        if len(parts) == 5 and parts[:2] == ["api", "pickup"]:
            if parts[2] != current:
                return self.send(409, {"message": "The demo restarted."})
            result = claim_pickup(db, TABLE, parts[3], parts[4])
            return self.send(result["statusCode"], json.loads(result["body"]))
        if len(parts) == 5 and parts[:2] == ["api", "deliver"]:
            run, index, quantity = parts[2:]
            if run != current:
                return self.send(409, {"message": "The demo restarted."})
            try:
                index, quantity = int(index), int(quantity)
            except ValueError:
                return self.send(400, {"message": "Invalid delivery stop."})
            result = confirm_delivery(db, TABLE, run, index, quantity, "priya")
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
            session.resource("dynamodb", **opts).create_table(
                TableName=TABLE, BillingMode="PAY_PER_REQUEST", KeySchema=[{"AttributeName":"pk","KeyType":"HASH"}],
                AttributeDefinitions=[{"AttributeName":"pk","AttributeType":"S"}])
            db.get_waiter("table_exists").wait(TableName=TABLE)
            seed()
            print(f"Blanket Run: http://127.0.0.1:{args.port}", flush=True)
            server.serve_forever()
        finally:
            emulator.terminate()
            emulator.wait()
