---
name: thinepod-physical-ai
description: Drive Thinepod Physical AI Workbench — submit OSMO-compatible cookbooks, publish GCS artifacts, advance stages.
---

# Thinepod Physical AI

Use when the user wants sim→train→eval flywheels on Thinepod without InfiniBand glue.

## Commands

```bash
tpa storage
tpa cookbook
tpa workflow submit --cookbook gcs-flywheel-smoke
tpa workflow artifacts <RUN_ID>
```

Or: `npx thinepod pa …` from the thinepod repo.

Formats: MP4, JSON, safetensors, URDF, MCAP under `orgs/{user}/runs/{runId}/{stage}/`.
