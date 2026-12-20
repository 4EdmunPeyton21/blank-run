"""Exercise API Gateway-style requests against the managed demo adapter locally."""
import json
import unittest
from uuid import uuid4

import boto3

from cloud_demo import dispatch


class CloudDemoTest(unittest.TestCase):
    def test_separate_judge_sessions_and_handoffs(self):
        db = boto3.client("dynamodb", endpoint_url="http://127.0.0.1:18000", region_name="us-east-1",
                          aws_access_key_id="localtest", aws_secret_access_key="localtest")
        table = "CloudDemoTest" + uuid4().hex
        db.create_table(TableName=table, BillingMode="PAY_PER_REQUEST",
                        KeySchema=[{"AttributeName": "session", "KeyType": "HASH"},
                                   {"AttributeName": "pk", "KeyType": "RANGE"}],
                        AttributeDefinitions=[{"AttributeName": name, "AttributeType": "S"}
                                              for name in ("session", "pk")])
        self.addCleanup(db.delete_table, TableName=table)
        db.get_waiter("table_exists").wait(TableName=table)

        def request(path, cookie="", method="GET", data=None):
            response = dispatch({"rawPath": path, "requestContext": {"http": {"method": method}},
                                 "cookies": [cookie], "headers": {"x-dispatch-demo": "1"},
                                 "body": json.dumps(data)}, db, table)
            self.assertEqual(response["statusCode"], 200, response)
            return response

        self.assertIn("Dispatch board", request("/")["body"])
        first, second = [request("/api/state") for _ in range(2)]
        a, b = [r["cookies"][0].split(";")[0] for r in (first, second)]
        self.assertNotEqual(a, b)
        run = json.loads(first["body"])["id"]
        request(f"/api/stress/{run}", a, "POST")
        request(f"/api/reduce-request/{run}", a, "POST", {"needed": 3})
        request(f"/api/claim/{run}/C", a, "POST")
        request(f"/api/deliver/{run}/0/3", a, "POST")
        request(f"/api/deliver/{run}/1/7", a, "POST")
        result = json.loads(request("/api/state", a)["body"])
        self.assertEqual((result["onboard"], result["delivered"]), (0, 10))
        self.assertTrue(all(c["ok"] for c in result["checks"]))
        reset = request("/api/reset", a, "POST")
        self.assertNotEqual(reset["cookies"][0].split(";")[0], a)
        self.assertEqual(request("/api/state", b)["body"], second["body"])
