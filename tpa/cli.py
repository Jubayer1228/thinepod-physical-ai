"""tpa — Thinepod Physical AI CLI."""

from __future__ import annotations

import argparse
import json
import sys

from tpa import __version__
from tpa.client import ThinepodPaClient


def _print(obj: object) -> None:
    print(json.dumps(obj, indent=2))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="tpa",
        description="Thinepod Physical AI — workflows on a shared GCS/local data layer",
    )
    p.add_argument("--version", action="version", version=f"tpa {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("storage", help="Show shared data layer backend")
    sub.add_parser("cookbook", help="List cookbook recipes")

    wf = sub.add_parser("workflow", help="Submit / advance / list artifacts")
    wf_sub = wf.add_subparsers(dest="wf_cmd", required=True)

    subm = wf_sub.add_parser("submit", help="Submit a cookbook workflow")
    subm.add_argument("--cookbook", default="gcs-flywheel-smoke")
    subm.add_argument("--live", action="store_true", help="Rent GPUs (default is dry-run with real artifacts)")
    subm.add_argument("--advance", action="store_true", default=True, help="Advance once after submit")

    adv = wf_sub.add_parser("advance", help="Advance a run")
    adv.add_argument("run_id")

    arts = wf_sub.add_parser("artifacts", help="List run artifacts")
    arts.add_argument("run_id")

    args = p.parse_args(argv)
    client = ThinepodPaClient()

    if args.cmd == "storage":
        _print(client.storage_info())
        return 0
    if args.cmd == "cookbook":
        data = client.cookbook()
        for r in data.get("recipes", []):
            print(f"{r['id']}\t{r['title']}")
        return 0
    if args.cmd == "workflow":
        if args.wf_cmd == "submit":
            created = client.submit_workflow(args.cookbook, dry_run=not args.live)
            run = created.get("run") or {}
            _print({"ok": True, "runId": run.get("id"), "dryRun": run.get("dryRun"), "status": run.get("status")})
            if args.advance and run.get("id"):
                out = client.advance(run["id"])
                advanced = out.get("run") or {}
                _print(
                    {
                        "advanced": True,
                        "status": advanced.get("status"),
                        "storagePrefix": advanced.get("storagePrefix"),
                        "backend": advanced.get("storageBackend"),
                        "tasks": [
                            {
                                "name": t.get("name"),
                                "status": t.get("status"),
                                "manifestUri": t.get("manifestUri"),
                            }
                            for t in advanced.get("tasks") or []
                        ],
                    }
                )
            return 0
        if args.wf_cmd == "advance":
            _print(client.advance(args.run_id))
            return 0
        if args.wf_cmd == "artifacts":
            _print(client.artifacts(args.run_id))
            return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
