# Thinepod Physical AI

**One CLI (`tpa`), one shared data contract, one Workbench** — Physical AI workflows on [Thinepod](https://github.com/Jubayer1228/thinepod) without owning InfiniBand clusters.

This repo mirrors the role of [nebius/nebius-physical-ai](https://github.com/nebius/nebius-physical-ai): cookbooks, CLI/SDK, and format contracts. **Compute and control plane live in Thinepod** (marketplace GPUs + Jetson + Cloud Run). **Artifacts live in Google Cloud Storage** (or local disk for dev).

## Niche (vs Nebius)

| | Nebius | Thinepod |
|---|---|---|
| Compute | Owned H100/B200/GB300 + InfiniBand | Rented marketplace GPUs + enrolled Jetson |
| Data layer | Nebius Object Storage (S3) | **GCS** `gs://thinepod-physical-ai/…` |
| Orchestration | SkyPilot on MK8s + `npa` | Thinepod Workbench + `tpa` / `thinepod pa` |
| Scale | Hyperscale VLA / multi-node | Small-to-mid flywheels that **actually ship** |

We do not pretend to replace 3.2 Tbps fabrics. We eliminate **glue code**: every stage reads/writes the same layout and formats (MP4, JSON, safetensors, URDF, MCAP).

## Layout

```
orgs/{userId}/runs/{runId}/run.json
orgs/{userId}/runs/{runId}/{stage}/manifest.json
orgs/{userId}/runs/{runId}/{stage}/episode.json
…
```

GPU hosts never need GCP keys — Thinepod mints short-lived HTTP PUT/GET URLs (`THINEPOD_ARTIFACT_PUT_URL`, `THINEPOD_INPUT_GET_URL`).

## Install

```bash
cd thinepod-physical-ai
python3 -m venv .venv && source .venv/bin/activate
pip install -e .

export THINEPOD_API=http://127.0.0.1:3001   # or prod URL + THINEPOD_SESSION_COOKIE
```

## Quickstart (real artifacts, no GPU)

With Thinepod API running (`npm run dev` in the thinepod repo):

```bash
tpa storage
tpa cookbook
tpa workflow submit --cookbook gcs-flywheel-smoke
tpa workflow artifacts <RUN_ID>
```

Or via the Thinepod CLI:

```bash
npx thinepod pa workflow submit --cookbook gcs-flywheel-smoke
```

## Live GPU stages

```bash
tpa workflow submit --cookbook live-rl-cartpole --live
```

Requires Thinepod billing + `VAST_API_KEY` on the server. Isaac/Cosmos need `NGC_API_KEY`.

## License

Apache-2.0

## Verify

```bash
THINEPOD_API=http://127.0.0.1:3001 python scripts/e2e_verify.py
```
