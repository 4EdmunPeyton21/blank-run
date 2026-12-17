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


class ClaimRace(unittest.TestCase):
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
