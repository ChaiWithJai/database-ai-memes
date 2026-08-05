# Database & AI Memes

API-sourced memes for Postgres, inference engineering, and AI lab communities.

## Browse

- [Postgres — 5 memes](postgres/)
- [Inference engineering — 5 memes](inference-engineering/)
- [AI labs — 5 memes](ai-labs/)

### Postgres

| | | |
|---|---|---|
| ![Explain before index](postgres/explain-before-index.png) | ![JSONB everything](postgres/jsonb-everything.png) | ![Autovacuum off](postgres/autovacuum-off.png) |
| ![Fix the query](postgres/fix-the-query.png) | ![Staging query](postgres/staging-query.png) | |

### Inference engineering

| | | |
|---|---|---|
| ![Benchmark p99](inference-engineering/benchmark-p99.png) | ![New quantization paper](inference-engineering/new-quant-paper.png) | ![GPU utilization](inference-engineering/gpu-utilization.png) |
| ![Profile the workload](inference-engineering/profile-the-workload.png) | ![Localhost benchmark](inference-engineering/localhost-benchmark.png) | |

### AI labs

| | | |
|---|---|---|
| ![Define success](ai-labs/define-success.png) | ![Benchmark cherry pick](ai-labs/benchmark-cherry-pick.png) | ![Mystery license](ai-labs/mystery-license.png) |
| ![Falsifiable hypothesis](ai-labs/falsifiable-hypothesis.png) | ![Demo ready](ai-labs/demo-ready.png) | |

## Rebuild

```sh
python3 build.py
```

That is it. No account, API key, package install, or image editor needed.

Templates and finished images come through the [Memegen.link API](https://memegen.link/). The locked catalog and captions live in [`formats.json`](formats.json); source details are written to [`formats/sources.json`](formats/sources.json).

Third-party template artwork belongs to its respective rights holders. The repository license covers only the code and original captions.
