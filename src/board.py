import json
import os

import boto3

from common import S, plain, respond
from seed import keys


def read_board(db, table):
    """One consistent snapshot of every item the board shows (TransactGetItems), or None if not seeded."""
    meta = db.get_item(TableName=table, Key={"pk": S("META#current")}, ConsistentRead=True).get("Item")
    if not meta:
        return None
    run = meta["run"]["S"]
    wanted = keys() + ["RUN#" + run, "OFFER#" + run] + ["DEMAND#" + e["S"] for e in meta["eligible"]["L"]] + ["VOL#" + e["S"] for e in meta["volunteers"]["L"]]
    rows = db.transact_get_items(TransactItems=[{"Get": {"TableName": table, "Key": {"pk": S(k)}}}
                                                for k in wanted])["Responses"]
    return build(run, {k: plain(r["Item"]) for k, r in zip(wanted, rows) if r.get("Item")})


def build(run, items):
    """Turn raw items into what the UI shows, plus the 'every item accounted for' checks. Pure function."""
    route, offer = items["RUN#" + run], items.get("OFFER#" + run, {})
    pick = lambda prefix: [v for k, v in items.items() if k.startswith(prefix)]
    points, bundles, vols = pick("POINT#"), pick("BUNDLE#"), pick("VOL#")
    ids = lambda item: item["pk"].split("#", 1)[1]
    stops = [{"shelter": s["shelter"].split("#")[-1], "quantity": int(s["quantity"])}
             for s in route["stops"] if s["quantity"]]
    events = [{**e, "t": int(e["t"]), "qty": int(e["qty"])} for h in [route, *bundles] for e in h.get("history", [])]
    return {
        "id": run, "winner": offer.get("winner", "").split("#")[-1], "quantity": int(offer.get("quantity", 0)),
        "onboard": int(route["onboard"]), "needed": int(route["stops"][0]["quantity"]),
        "surplus": int(route["surplus"]), "stops": stops, "driver": route.get("volunteer", ""),
        "shelterNames": {k.split("#")[-1]: v for k, v in route.get("names", {}).items()},
        "points": [{"id": ids(p), "name": p["name"], "donated": int(p["donated"]), "available": int(p["available"]),
                    "claimed": int(p["claimed"]),
                    "bundles": [{"id": ids(b), "kind": b["kind"], "quantity": int(b["quantity"]),
                                 "winner": b.get("winner", "")} for b in sorted(bundles, key=ids) if b["point"] == ids(p)]}
                   for p in sorted(points, key=ids)],
        "volunteers": [{"id": ids(v), "name": v["name"], "capacity": int(v["capacity"]), "room": int(v["room"]),
                        "picked": int(v["picked"])} for v in sorted(vols, key=ids)],
        "ledger": sorted(events, key=lambda e: e["t"], reverse=True)[:40],
        "checks": checks(route, points, bundles, vols),
    }


def checks(route, points, bundles, vols):
    """Conservation rules. Each says what it compares, so a failure is easy to read."""
    ids = lambda item: item["pk"].split("#", 1)[1]
    open_qty = lambda p: sum(b["quantity"] for b in bundles if b["point"] == ids(p) and "winner" not in b)
    won_qty = lambda p: sum(b["quantity"] for b in bundles if b["point"] == ids(p) and "winner" in b)
    stop_total = sum(s["quantity"] for s in route["stops"])
    driver = next((v for v in vols if ids(v) == route.get("volunteer")), None)
    donated, shelf = sum(p["donated"] for p in points), sum(p["available"] for p in points)
    carried = sum(v["picked"] for v in vols)
    rules = [
        ("Each collection point: donated = on the shelf + claimed",
         all(p["donated"] == p["available"] + p["claimed"] for p in points), f"{donated} donated"),
        ("Shelf counts match the open bundles",
         all(p["available"] == open_qty(p) and p["claimed"] == won_qty(p) for p in points), f"{shelf} on shelves"),
        ("Each volunteer: capacity = room left + carrying, and carrying = their pickups",
         all(v["capacity"] == v["room"] + v["picked"] and v["picked"] == sum(x["quantity"] for x in v["pickups"])
             and v["picked"] == sum(b["quantity"] for b in bundles if b.get("winner") == ids(v)) for v in vols),
         f"{carried} being carried"),
        ("The delivery van: on board = shelter stops + unassigned",
         route["onboard"] == stop_total + route["surplus"] and (driver is None or driver["picked"] == route["onboard"]),
         f"{route['onboard']} on board = {stop_total} + {route['surplus']}"),
        ("Everything donated is on a shelf or in a volunteer's vehicle", donated == shelf + carried,
         f"{donated} donated = {shelf} on shelves + {carried} in vehicles"),
    ]
    return [{"label": label, "ok": ok, "detail": detail} for label, ok, detail in rules]


def board_handler(event_, context):
    db = boto3.client("dynamodb", endpoint_url=os.getenv("DYNAMODB_ENDPOINT"))
    board = read_board(db, os.environ["TABLE_NAME"])
    if board is None:
        return respond(404, "Not seeded")
    return {"statusCode": 200, "body": json.dumps(board)}
