#!/usr/bin/env python3
"""End-to-end verification of thinepod-physical-ai against a live Thinepod API.

  THINEPOD_API=http://127.0.0.1:3001 python scripts/e2e_verify.py
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request

from tpa.client import ThinepodPaClient


def fail(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(1)


def ok(msg: str) -> None:
    print(f"OK  {msg}")


def main() -> int:
    client = ThinepodPaClient()
    print(f"API {client.api_base}")

    # 1) storage probe
    storage = client.storage_info()
    if not storage.get("configured"):
        fail(f"storage not configured: {storage}")
    if storage.get("backend") not in ("gcs", "local"):
        fail(f"unexpected backend: {storage}")
    ok(f"storage backend={storage['backend']} root={storage.get('rootUri')}")

    # 2) cookbook includes flywheel
    book = client.cookbook()
    ids = {r["id"] for r in book.get("recipes", [])}
    if "gcs-flywheel-smoke" not in ids:
        fail(f"gcs-flywheel-smoke missing; have {sorted(ids)[:8]}…")
    ok(f"cookbook recipes={len(ids)} includes gcs-flywheel-smoke")

    # 3) submit + advance flywheel (dry-run with real artifacts)
    created = client.submit_workflow("gcs-flywheel-smoke", dry_run=True)
    run = created.get("run") or {}
    run_id = run.get("id")
    if not run_id:
        fail(f"no run id: {created}")
    ok(f"submitted run={run_id} dryRun={run.get('dryRun')}")

    advanced = client.advance(run_id)
    arun = advanced.get("run") or {}
    if arun.get("status") != "succeeded":
        fail(f"advance status={arun.get('status')} err={arun.get('errorMessage')}")
    tasks = arun.get("tasks") or []
    if len(tasks) != 4:
        fail(f"expected 4 tasks got {len(tasks)}")
    manifests = [t.get("manifestUri") for t in tasks if t.get("manifestUri")]
    if len(manifests) < 4:
        fail(f"expected 4 manifests got {len(manifests)}: {manifests}")
    ok(f"flywheel advanced storagePrefix={arun.get('storagePrefix')}")
    for t in tasks:
        ok(f"  stage {t['name']} → {t.get('manifestUri')}")

    # 4) artifacts list
    arts = client.artifacts(run_id)
    objects = arts.get("objects") or []
    if len(objects) < 4:
        fail(f"artifacts too few: {len(objects)}")
    ok(f"artifacts listed count={len(objects)} backend={arts.get('backend')}")

    # 5) HTTP GET via signed artifact URL (if present)
    get_url = tasks[0].get("artifactGetUrl")
    if get_url:
        with urllib.request.urlopen(get_url, timeout=30) as resp:
            body = resp.read()
        data = json.loads(body.decode("utf-8"))
        if data.get("stage") != tasks[0]["name"] and "stage" not in data:
            # manifest may nest stage
            if "stage" not in data:
                fail(f"artifact GET body unexpected: {body[:200]!r}")
        ok(f"signed GET ok bytes={len(body)} keys={list(data)[:6]}")
    else:
        ok("signed GET skipped (no artifactGetUrl on task — still have manifestUri)")

    # 6) second cookbook path: orchestrator-smoke live local (no GPU)
    created2 = client.submit_workflow("orchestrator-smoke", dry_run=False)
    run2 = created2.get("run") or {}
    rid2 = run2.get("id")
    if not rid2:
        fail("orchestrator-smoke submit failed")
    adv2 = client.advance(rid2)
    r2 = adv2.get("run") or {}
    if r2.get("status") != "succeeded":
        fail(f"orchestrator live status={r2.get('status')} {r2.get('errorMessage')}")
    ok(f"orchestrator-smoke live local run={rid2}")

    print("\nALL PIECES OK")
    return 0


if __name__ == "__main__":
    # Allow running without editable install if PYTHONPATH set
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    raise SystemExit(main())
