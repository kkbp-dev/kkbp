"""Import every face type (headmod) bundle scripts/export-heads.sh made and write one report of what
looks wrong on each face, worst first, with renders (blender/head_report.py does the checks).

    python3 importer/tests/harness/heads.py [heads folder] [--blender min] [--jobs N] [--again]

The folder defaults to batch_exporter_testing/heads/kk. Each head's results go to
<folder>/report/<key>/, and the report to <folder>/report/index.html. A head that already has a
report is skipped unless --again is given, so a stopped run picks up where it left off.
"""

import argparse
import concurrent.futures
import html
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run  # noqa: E402

HEADS = run.REPO / "batch_exporter_testing" / "heads" / "kk"
# Ordered worst first in the report.
SEVERITY = {"import failed": 0, "hook failed": 0, "check failed": 1, "render failed": 1, "face rig missing": 1,
            "spike at rest": 2, "face rig off the eyes": 2, "face control off the skin": 3,
            "spike in a shape key": 4, "warning": 5}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", nargs="?", default=str(HEADS))
    parser.add_argument("--blender", default="min")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--again", action="store_true")
    args = parser.parse_args()
    folder = Path(args.folder).resolve()
    build = run._builds(run._load_config(), [args.blender])[args.blender]
    wheel = run.pillow_wheel()
    heads = _heads(folder)
    report = folder / "report"
    report.mkdir(exist_ok=True)

    todo = [(key, name, bundle) for key, name, bundle in heads
            if bundle is not None and (args.again or not (report / key / "report.json").exists())]
    print(f"== {len(heads)} face types, {sum(1 for h in heads if h[2])} with a bundle; {len(todo)} to import", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(_one, build, wheel, report / key, bundle): (key, name) for key, name, bundle in todo}
        for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
            key, name = futures[future]
            print(f"  {i}/{len(todo)} {key} {name}: {future.result()}", flush=True)
    page = _write_page(folder, heads)
    print(f"== Report: {page}")


def _heads(folder):
    """[(key, name, bundle folder or None)] in the game's order."""
    seen, out = set(), []
    with open(folder / "heads.json", encoding="utf-8-sig") as f:
        for h in json.load(f):
            if h["key"] in seen:
                continue
            seen.add(h["key"])
            bundle = None
            head = folder / f"head {h['key']}"
            if head.is_dir():
                bundle = next((b for b in sorted(head.iterdir()) if (b / "manifest.json").is_file()), None)
            out.append((h["key"], h["name"], bundle))
    return out


def _one(build, wheel, out, bundle):
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    profile = run.addon_profile(out)
    copy = run.copy_bundle(bundle, out / "bundle")  # hard links: the import writes only into kkbp_cache/
    command = [build["path"], "--background", "--factory-startup", "--python-exit-code", "1",
               "--python", str(run.HARNESS / "blender" / "head_report.py"), "--",
               "--bundle", str(copy), "--pillow", str(wheel), "--out", str(out / "report.json"),
               "--renders", str(out / "face")]
    started = time.monotonic()
    with open(out / "blender.log", "w", encoding="utf-8") as log:
        try:
            code = subprocess.run(command, env={**os.environ, "BLENDER_USER_RESOURCES": str(profile)},
                                  stdout=log, stderr=subprocess.STDOUT, timeout=run.TIMEOUT_SECONDS).returncode
        except subprocess.TimeoutExpired:
            code = None
    shutil.rmtree(copy, ignore_errors=True)
    shutil.rmtree(profile, ignore_errors=True)
    if code != 0 or not (out / "report.json").exists():
        (out / "report.json").write_text(json.dumps({"findings": [{
            "kind": "import failed", "detail": f"Blender exited with {code}; see blender.log"}]}), encoding="utf-8")
        return f"Blender exited with {code}"
    findings = json.loads((out / "report.json").read_text(encoding="utf-8"))["findings"]
    return f"{len(findings)} finding(s) in {time.monotonic() - started:.0f} s"


def _write_page(folder, heads):
    report = folder / "report"
    rows = []
    for key, name, bundle in heads:
        path = report / key / "report.json"
        if bundle is None:
            rows.append((-1, key, name, [{"kind": "not exported", "detail": "no bundle"}], None))
            continue
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        findings = sorted(data["findings"], key=lambda f: SEVERITY.get(f["kind"], 6))
        worst = min((SEVERITY.get(f["kind"], 6) for f in findings), default=9)
        rows.append((worst, key, name, findings, data))
    rows.sort(key=lambda r: (r[0], r[2].lower()))
    counts = {}
    for worst, *_ in rows:
        counts[worst] = counts.get(worst, 0) + 1
    clean = sum(1 for r in rows if r[0] >= 5)
    out = ["<!doctype html><meta charset=utf-8><title>Face types</title><style>",
           "body{font:14px system-ui,sans-serif;margin:16px;background:#fafafa;color:#222}",
           "table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #ddd;padding:6px;vertical-align:top;text-align:left}",
           "img{width:180px;height:180px;object-fit:cover;background:#ccc}.k{font-family:monospace;color:#666}",
           ".s0,.s1{color:#b00020}.s2{color:#b85c00}.s3,.s4{color:#7a6a00}.s5{color:#666}li{margin:2px 0}",
           "@media (prefers-color-scheme:dark){body{background:#181818;color:#ddd}td,th{border-color:#333}}</style>",
           f"<h1>Face types: {len(rows)} imported</h1>",
           f"<p>{clean} with nothing but warnings. Worst first; renders at rest and with the jaw open.</p>",
           "<table><tr><th>Face type</th><th>Rest</th><th>Open</th><th>Findings</th></tr>"]
    for worst, key, name, findings, data in rows:
        items = "".join(f"<li class=s{SEVERITY.get(f['kind'], 6)}><b>{html.escape(f['kind'])}</b>: "
                        f"{html.escape(str(f['detail']))[:600]}</li>" for f in findings) or "<li>nothing found</li>"
        imgs = "".join(f"<td><img loading=lazy src='{html.escape(key)}/face_{v}.png' alt=''></td>"
                       if (report / key / f"face_{v}.png").exists() else "<td></td>" for v in ("rest", "open"))
        out.append(f"<tr><td>{html.escape(name)}<div class=k>{html.escape(key)}</div></td>{imgs}<td><ul>{items}</ul></td></tr>")
    out.append("</table>")
    page = report / "index.html"
    page.write_text("\n".join(out), encoding="utf-8")
    return page


if __name__ == "__main__":
    main()
