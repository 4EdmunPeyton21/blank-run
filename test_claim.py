"""Integration test against an already running, disposable DynamoDB Local."""
import json
import os
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from uuid import uuid4

import boto3

from src.handler import lambda_handler
from src.board import read_board
from src.dispatch import change_request, confirm_delivery
from src.handler import claim
from src.seed import load, seed_items


class ClaimRace(unittest.TestCase):
    def test_delivery_handoffs(self):
        db = boto3.client("dynamodb", endpoint_url="http://127.0.0.1:18000", region_name="us-east-1",
                          aws_access_key_id="localtest", aws_secret_access_key="localtest")
        table = "DeliveryTest" + uuid4().hex
        db.create_table(TableName=table, BillingMode="PAY_PER_REQUEST",
                        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
                        AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}])
        self.addCleanup(db.delete_table, TableName=table)
        db.get_waiter("table_exists").wait(TableName=table)
        for needed in (3, 0, 10):
            run = uuid4().hex
            load(db, table, seed_items(run))
            self.assertEqual(change_request(db, table, run, "A", needed)["statusCode"], 200)
            if needed < 10:
                self.assertEqual(confirm_delivery(db, table, run, 0, 10, "priya")["statusCode"], 409)
                self.assertEqual(claim(db, table, run, run + "#B")["statusCode"], 200)
            total = 0
            for count, stop in enumerate(read_board(db, table)["stops"], 1):
                args = (db, table, run, stop["index"], stop["quantity"], "priya")
                self.assertEqual(confirm_delivery(*args)["statusCode"], 200)
                self.assertEqual(confirm_delivery(*args)["statusCode"], 200)
                total += stop["quantity"]
                board = read_board(db, table)
                self.assertEqual((board["delivered"], board["onboard"]), (total, 10 - total))
                self.assertEqual(sum(e["kind"] == "delivered" for e in board["ledger"]), count)
                self.assertTrue(all(c["ok"] for c in board["checks"]), board["checks"])
            self.assertEqual(total, 10)

    def test_simultaneous_claims(self):
        table = "ClaimTest" + uuid4().hex
        env = dict(TABLE_NAME=table, DYNAMODB_ENDPOINT="http://127.0.0.1:18000",
                   AWS_DEFAULT_REGION="us-east-1", AWS_ACCESS_KEY_ID="localtest",
                   AWS_SECRET_ACCESS_KEY="localtest")
        with patch.dict(os.environ, env):
            ledger = boto3.resource("dynamodb", endpoint_url=env["DYNAMODB_ENDPOINT"]).create_table(
                TableName=table, BillingMode="PAY_PER_REQUEST",
                KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
                AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}])
            self.addCleanup(ledger.delete)
            ledger.wait_until_exists()
            rows = [
                {"pk": "OFFER#one", "quantity": 4, "eligible": {"B", "C"}, "run": "RUN#one"},
                {"pk": "RUN#one", "onboard": 10, "surplus": 4, "stops": [{"shelter": "A", "quantity": 6}]},
                {"pk": "DEMAND#B", "unmet": 4}, {"pk": "DEMAND#C", "unmet": 4},
            ]
            for row in rows:
                ledger.put_item(Item=row)

            def invoke(shelter):
                event = {"pathParameters": {"offerId": "one"}, "requestContext": {
                    "authorizer": {"jwt": {"claims": {"sub": shelter}}}}}
                return lambda_handler(event, None)

            barrier = threading.Barrier(2)

            def race(shelter):
                barrier.wait(timeout=10)
                return shelter, invoke(shelter)

            with ThreadPoolExecutor(max_workers=2) as pool:
                results = dict(pool.map(race, ["B", "C"]))
            print("Race:", results)
            self.assertEqual(sorted(r["statusCode"] for r in results.values()), [200, 409])

            def read(pk):
                return ledger.get_item(Key={"pk": pk}, ConsistentRead=True)["Item"]

            winner = read("OFFER#one")["winner"]
            loser = "C" if winner == "B" else "B"
            self.assertEqual(results[winner]["statusCode"], 200)
            self.assertEqual(json.loads(results[loser]["body"])["message"], "Already claimed")
            self.assertEqual(invoke(winner)["statusCode"], 200)
            run = read("RUN#one")
            self.assertEqual(run["stops"], [{"shelter": "A", "quantity": 6}, {"shelter": winner, "quantity": 4}])
            self.assertEqual((run["surplus"], run["onboard"]), (0, 10))
            self.assertEqual((read("DEMAND#" + winner)["unmet"], read("DEMAND#" + loser)["unmet"]), (0, 4))


if __name__ == "__main__":
    unittest.main()
