"""The bookkeeping of scripts/export-heads.sh, over <output>/heads.json and <output>/head <key>/.

    python3 scripts/export_heads.py todo <output> [keys or names, comma-separated]
    python3 scripts/export_heads.py total <output>
    python3 scripts/export_heads.py summary <output> [keys or names, comma-separated]
"""

import glob
import json
import os
import sys


def heads(out):
    """{key: name}, in the game's order; two ids with one key are the same head."""
    found = {}
    with open(os.path.join(out, "heads.json"), encoding="utf-8-sig") as f:
        for h in json.load(f):
            found.setdefault(h["key"], h["name"])
    return found


def exported(out, key):
    folder = os.path.join(out, f"head {key}")
    return os.path.isdir(folder) and any(os.path.isfile(os.path.join(folder, b, "manifest.json"))
                                         for b in os.listdir(folder))


def main():
    what, out = sys.argv[1], sys.argv[2]
    names = heads(out)
    wanted = {w.strip() for w in (sys.argv[3] if len(sys.argv) > 3 else "").split(",") if w.strip()}
    if wanted:
        names = {k: n for k, n in names.items() if k in wanted or n in wanted}
    if what == "todo":
        for key, name in names.items():
            if not exported(out, key):
                print(key)
    elif what == "total":
        print(len(names))
    elif what == "summary":
        last = {}
        for path in sorted(glob.glob(os.path.join(out, "results", "batch-*.json"))):
            try:
                with open(path, encoding="utf-8-sig") as f:
                    result = json.load(f)
            except ValueError:
                continue  # a batch the timeout stopped: auto-export.sh printed no result
            for h in result.get("heads", []):
                if h["key"] in names:
                    last[h["key"]] = h
        done = sum(1 for key in names if exported(out, key))
        print(f"== {done} of {len(names)} face types exported to {out}")
        for key, h in last.items():
            if h.get("state") != "succeeded" and not exported(out, key):
                print(f"  failed: {key} {names.get(key)}: {h.get('error')}")
        for key in names:
            if not exported(out, key) and key not in last:
                print(f"  not exported: {key} {names[key]} (its batch gave no result)")


if __name__ == "__main__":
    main()
