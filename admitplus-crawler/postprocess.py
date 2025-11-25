"""
postprocess.py
- Reads per-university JSONL outputs (produced by spiders)
- Merges them into normalized outputs: universities.jsonl, colleges.jsonl, programs.jsonl
- For applications: performs versioning using utils/versioning.py and saves outputs/applications.jsonl
"""

import json
from pathlib import Path
from utils.versioning import load_store, save_store, version_app

OUTPUTS = Path("outputs")
OUTPUTS.mkdir(exist_ok=True)

PER_UNI_PATTERNS = [
    ("stanford_universities.jsonl","stanford_colleges.jsonl","stanford_programs.jsonl","stanford_applications.jsonl"),
    ("berkeley_universities.jsonl","berkeley_colleges.jsonl","berkeley_programs.jsonl","berkeley_applications.jsonl"),
    ("oxford_universities.jsonl","oxford_colleges.jsonl","oxford_programs.jsonl","oxford_applications.jsonl"),
    ("nus_universities.jsonl","nus_colleges.jsonl","nus_programs.jsonl","nus_applications.jsonl"),
]

def read_jsonl(path):
    out = []
    p = OUTPUTS / path
    if not p.exists():
        return []
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            out.append(json.loads(line))
    return out

def write_jsonl(path, items):
    p = OUTPUTS / path
    with open(p, "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")

def merge_all():
    all_unis = []
    all_colleges = []
    all_programs = []
    applications = []

    for uni_f, col_f, prog_f, app_f in PER_UNI_PATTERNS:
        all_unis.extend(read_jsonl(uni_f))
        all_colleges.extend(read_jsonl(col_f))
        all_programs.extend(read_jsonl(prog_f))
        applications.extend(read_jsonl(app_f))

    # remove duplicates by id for universities/colleges/programs
    def uniq_by_id(items):
        seen = {}
        for it in items:
            seen[str(it["id"])] = it
        return list(seen.values())

    all_unis = uniq_by_id(all_unis)
    all_colleges = uniq_by_id(all_colleges)
    all_programs = uniq_by_id(all_programs)

    write_jsonl("universities.jsonl", all_unis)
    write_jsonl("colleges.jsonl", all_colleges)
    write_jsonl("programs.jsonl", all_programs)

    # APPLICATIONS: versioning
    store = load_store()  # dict keyed by program_id
    inserted = 0
    updated = 0
    unchanged = 0
    for app in applications:
        store, changed, action = version_app(app, store)
        if changed and action == "inserted":
            inserted += 1
        elif changed and action == "updated":
            updated += 1
        else:
            unchanged += 1

    # write flat applications.jsonl — show latest record per program
    final_apps = list(store.values())
    write_jsonl("applications.jsonl", final_apps)
    save_store(store)
    print(f"Postprocess summary: inserted={inserted}, updated={updated}, unchanged={unchanged}, total_programs={len(store)}")

if __name__ == "__main__":
    merge_all()
