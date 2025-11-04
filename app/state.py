import json, os, time
from collections import defaultdict

_STATE_FILE = "data/state.json"

def _load():
    if os.path.exists(_STATE_FILE):
        with open(_STATE_FILE,"r",encoding="utf-8") as f: return json.load(f)
    return {
        "USERS": {"u1":{"home_area":"Al Sadd","work_area":"West Bay","has_vehicle":True,"has_family":True,"language":"en","loyalty_points":120,"history":["clinic:c1","parking:p1","garage:g1","event:e1"]}},
        "LOYALTY_LEDGER": {"u1":[]}
    }

def _save(obj):
    with open(_STATE_FILE,"w",encoding="utf-8") as f: json.dump(obj,f)

_state = _load()
USERS = _state["USERS"]
LOYALTY_LEDGER = defaultdict(list, _state["LOYALTY_LEDGER"])

def add_points(user_id: str, pts: int, reason: str):
    USERS[user_id]["loyalty_points"] = int(USERS[user_id].get("loyalty_points",0)) + int(pts)
    LOYALTY_LEDGER[user_id].append((time.time(), int(pts), reason))
    _save({"USERS": USERS, "LOYALTY_LEDGER": dict(LOYALTY_LEDGER)})
