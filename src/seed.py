"""Illustrative seed data (invented names, one imaginary city ward). Load it with:
    python src/seed.py --table <table> [--endpoint http://127.0.0.1:8000] [--sub A=<jwt-sub> --sub B=... --sub C=...] [--vol arjun=<jwt-sub> ...]
Uses the default boto3 credential chain; it never reads or stores credentials itself."""
import argparse
import time
from uuid import uuid4

LOAD = 10
POINTS = {"P1": ("Northgate Neighbourhood Drop Box", 22), "P2": ("Sector Nine Market Collection Table", 14),
          "P3": ("Metro Gate Four Warmth Desk", 10)}
# bundle id: (point, kind, quantity, claimed by)
BUNDLES = {"b0": ("P1", "blankets", 10, "priya"), "b1": ("P1", "blankets", 8, None), "b2": ("P1", "jackets", 4, None),
           "b3": ("P2", "blankets", 6, None), "b4": ("P2", "blankets", 5, None), "b5": ("P2", "jackets", 3, None),
           "b6": ("P3", "blankets", 10, None)}
VOLUNTEERS = {"priya": ("Priya", 10), "arjun": ("Arjun", 12), "meera": ("Meera", 12), "kabir": ("Kabir", 8),
              "sana": ("Sana", 8)}
SHELTER_NAMES = {"A": "Kalindi Gali Night Shelter", "B": "Old Fort Road Porta-cabin Shelter",
                 "C": "Riverbank Rain Basera (Unit B)"}


def keys():
    """Fixed keys the board reads. Volunteer, run and shelter keys come from META#current."""
    return [f"POINT#{p}" for p in POINTS] + [f"BUNDLE#{b}" for b in BUNDLES]


def seed_items(run=None, subs=None, vols=None):
    run = run or uuid4().hex
    who = lambda v: (vols or {}).get(v, v)  # volunteer id -> JWT sub when deploying
    subs = subs or {"A": "A", "B": run + "#B", "C": run + "#C"}
    now = int(time.time() * 1000)
    eligible = [subs["B"], subs["C"]]
    items = [
        {"pk": "META#current", "run": run, "eligible": eligible, "volunteers": [who(v) for v in VOLUNTEERS]},
        {"pk": "RUN#" + run, "onboard": LOAD, "surplus": 0, "volunteer": who("priya"), "eligible": set(eligible),
         "stops": [{"shelter": subs["A"], "quantity": LOAD}], "names": {subs[k]: v for k, v in SHELTER_NAMES.items()},
         "history": [{"t": now, "kind": "run_loaded", "who": who("priya"), "qty": LOAD, "ref": run}]},
        *[{"pk": f"DEMAND#{subs[k]}", "unmet": LOAD} for k in "BC"],
    ]
    for pid, (name, donated) in POINTS.items():
        claimed = sum(q for p, _, q, w in BUNDLES.values() if p == pid and w)
        items.append({"pk": "POINT#" + pid, "name": name, "donated": donated, "available": donated - claimed,
                      "claimed": claimed})
    for bid, (pid, kind, qty, winner) in BUNDLES.items():
        item = {"pk": "BUNDLE#" + bid, "point": pid, "kind": kind, "quantity": qty, "history": []}
        if winner:
            item["winner"] = who(winner)
            item["history"] = [{"t": now, "kind": "pickup_claimed", "who": who(winner), "qty": qty, "ref": bid}]
        items.append(item)
    for vid, (name, capacity) in VOLUNTEERS.items():
        mine = [{"bundle": b, "quantity": q} for b, (_, _, q, w) in BUNDLES.items() if w == vid]
        picked = sum(m["quantity"] for m in mine)
        items.append({"pk": "VOL#" + who(vid), "name": name, "capacity": capacity, "room": capacity - picked,
                      "picked": picked, "pickups": mine})
    return items


def load(db, table, items):
    """Write all items in ONE transaction, so a reset is never seen half-done."""
    from boto3.dynamodb.types import TypeSerializer
    ser = TypeSerializer()
    puts = [{"Put": {"TableName": table, "Item": {k: ser.serialize(v) for k, v in item.items()}}} for item in items]
    db.transact_write_items(TransactItems=puts)


if __name__ == "__main__":
    import boto3
    parser = argparse.ArgumentParser()
    parser.add_argument("--table", required=True)
    parser.add_argument("--endpoint")
    parser.add_argument("--region")
    parser.add_argument("--sub", action="append", default=[], metavar="A=<jwt sub>")
    parser.add_argument("--vol", action="append", default=[], metavar="arjun=<jwt sub>")
    args = parser.parse_args()
    chosen = dict(s.split("=", 1) for s in args.sub) or None
    load(boto3.client("dynamodb", endpoint_url=args.endpoint, region_name=args.region), args.table, seed_items(subs=chosen, vols=dict(v.split("=", 1) for v in args.vol) or None))
    print("Seeded", args.table)
