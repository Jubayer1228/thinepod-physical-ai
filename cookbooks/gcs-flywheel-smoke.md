# GCS flywheel smoke

Runs entirely on the Thinepod control plane (no GPU rent). Publishes:

1. **simulation** → episode.json + sidecar
2. **synthetic-data** → reads prior manifest, writes augmented payload
3. **train-policy** → checkpoint.safetensors.json pointer
4. **evaluate** → decision.json gate

```bash
tpa workflow submit --cookbook gcs-flywheel-smoke
```

Artifacts appear under `gs://thinepod-physical-ai/orgs/{user}/runs/{runId}/` (or local `.thinepod/physical-ai-data` when GCS is unavailable).
