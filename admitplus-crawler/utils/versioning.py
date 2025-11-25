import json
from datetime import datetime
from pathlib import Path
from utils.helpers import hash_app

STORE_PATH = Path("outputs") / "application_versions.json"

def load_store():
    if STORE_PATH.exists():
        with open(STORE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_store(store):
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2, ensure_ascii=False)

def version_app(new_app: dict, store: dict):
    """
    store: dict keyed by program_id -> {current_record}
    If changed: mark old valid_to and is_current False, insert new record as current.
    Returns (updated_store, changed_bool)
    """
    pid = str(new_app["program_id"])
    new_hash = hash_app(new_app)
    now = datetime.utcnow().isoformat()
    existing = store.get(pid)
    if not existing:
        # insert as new
        rec = new_app.copy()
        rec["hash"] = new_hash
        rec["valid_from"] = now
        rec["valid_to"] = None
        rec["is_current"] = True
        store[pid] = rec
        return store, True, "inserted"
    else:
        if existing.get("hash") != new_hash:
            # close old
            existing["valid_to"] = now
            existing["is_current"] = False
            # create new
            rec = new_app.copy()
            rec["hash"] = new_hash
            rec["valid_from"] = now
            rec["valid_to"] = None
            rec["is_current"] = True
            # For simplicity store only latest record per program_id and keep last closed in history not stored here.
            store[pid] = rec
            return store, True, "updated"
        else:
            return store, False, "unchanged"
