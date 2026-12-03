# Architecture

What the simulator is, what it is made of, and the rules its parts obey.
Section numbers are deliberately not sequential (they predate the split into
ARCHITECTURE / DECISIONS / FINDINGS / OPEN_ISSUES), so cross-references resolve.

---

## 1. What this is

A trace-driven simulator for two workflow-aware serving mechanisms:

1. **Ski-rental KV cache retention.** Keep-vs-evict as an online rent-or-buy
   problem: deterministic, randomized, and a learning-augmented variant using
   a workflow-graph hint about reuse time.
2. **Least-slack-first scheduling**, where slack comes from the workflow DAG's
   critical path rather than arrival time.

`simulator/` never calls a model at run time. MAARA is the *workload being
modelled*, not a dependency.

**The engine must stay concurrent.** An earlier version processed one request
at a time, so holding a cache entry never blocked anyone, "rent" was always
zero, and retention could show no effect. Any change that drifts back toward
serial execution defeats the project.

---

## 2. Files

Layout as of the Milestone 2 cleanup. The split is by **provenance**: `data/`
holds measured inputs that cannot be regenerated, `results/` holds output that
can, and `probes/` is the only place that talks to a live model server.

| path | contents |
|---|---|
| `maara/` | The agent pipeline that generates the workload. `orchestrator.run` is the entry point |
| `maara/agents/` | The role agents: coder, debugger, evaluator, issue_parser, navigator, retriever, test_runner |
| `maara/sandbox.py` | One definition of what the coding agent may see and touch (`EXCLUDED_DIRS`, `is_agent_visible`) |
| `maara/prompt_layout.py` | `MAARA_PROMPT_LAYOUT` block-ordering switch |
| `maara/tracing.py` | One JSONL row per LLM call, plus the prompt sidecar |
| `simulator/workload.py` | `CostModel`, `StageTokens`, `CpuStageSeconds`, `WorkloadConfig`, `generate_trace()` — unrolls MAARA's DAG into a replayable trace |
| `simulator/engine.py` | Continuous-batching engine: shared KV budget, wait queue, block-hash prefix cache with refcounts, eviction, rent accounting |
| `simulator/policies.py` | Schedulers (FCFS, SJF, EDF, LSF, program-fcfs, PLAS, Gittins variants, gts, kleinrock-switch, ...) and retention policies (LRU, keep-all, evict-now, ski-rental, ski-rental-pred, Belady variants, offline-ref). `SCHEDULERS` / `RETENTIONS` are the registries |
| `simulator/trace_loader.py` | Replay of real traces: segmentation, config fingerprinting, prefix recovery, cache-hit detection |
| `simulator/ollama_cache.py` | Model of Ollama's own prompt cache. Rule frozen as v2 from llama.cpp source (DECISIONS §19); held-out recall 81% / 80%, misses all in `issue_parser` (FINDINGS §22, OPEN_ISSUES §24) |
| `probes/calibrate.py` | Calibration harness. Measures rather than assumes. **Calls the model** |
| `probes/ollama_cache_probe.py` | Probes for slot count, capacity and prefix affinity. **Calls the model** |
| `analysis/analyze_trace.py` | Token distributions, gap histogram, break-even band, figures |
| `analysis/check_trace_clean.py` | Gate: verifies a collected trace saw only its sandbox |
| `analysis/pass_at_1.py` | pass@1 per configuration from the committed outcome rows |
| `experiments/collect_humaneval.py` | Runs the HumanEval tasks and collects traces. **Calls the model** |
| `experiments/run_retention_grid.py` | retention x scheduler grid with utilisation calibration |
| `experiments/scheduling_map.py` | scheduler x load x batch maps; the main driver for every scheduling finding |
| `experiments/score_*.py`, `go_e5.py`, `gittins_select.py`, `when_grouping.py` | Pre-registered scorers, one per DECISIONS phase; each reproduces a FINDINGS section from a results JSON |
| `experiments/plot_m3.py` | Report figures (`make figures-m3`) |
| `data/traces/` | The committed traces and prompt sidecars. Measured; never regenerate |
| `data/calibration/measured.json` | Calibration output, auto-loaded by `workload.py`. `CostModel.provenance()` prints MEASURED vs PLACEHOLDER |
| `data/outcomes/` | HumanEval pass/fail rows from the real runs |
| `data/demo_target/` | The fixture the orchestrator demo repairs |

**Workload sources.** Drivers reach traces only through `resolve_workload(name, seed, arrival_rate)` in `simulator/workload_sources.py` (via `experiments/common.build`), never through `load_trace` directly. MAARA names (`TRACE_SETS` plus the sealed names) are served by a built-in entry that makes the same `load_trace` call as before; a public-trace adapter calls `register_source(name_or_prefix, fn, ...)` and returns `Task` objects. An entry may be `sealed` (same `MAARA_POLICIES_FROZEN` gate, DECISIONS §26), may bring its own `estimator_factory` (the stock estimator is wired to MAARA stage names) and may restrict `supports_deadline_basis`, which `scheduling_map` checks before any run. Helpers shared by the drivers live in `experiments/common.py`; the old driver modules re-export them.

Run `make help` for one entry point per task, or:

```
./venv/bin/python -m simulator.engine --help
```

---

## 10. Oracle fields — do not leak to online policies

`generate_trace()` samples loop trip counts up front and emits the realized path,
so the trace object literally contains the future. `Node.next_reuse_node`,
`Node.next_reuse_gap_s`, and `Node.critical_path_remaining` are oracle fields.
They exist for offline Belady/OPT and for constructing the *noisy hint* the
learning-augmented ski-rental variant receives. An online policy reading them
directly invalidates the comparison.

---


## 12. On vLLM

Position taken with the user: model vLLM's semantics, do not implement inside it.
vLLM requires CUDA (user is on Metal), and the competitive-ratio method needs
offline Belady, which cannot be computed on a live server. Useful detail for the
writeup: **vLLM's automatic prefix caching evicts with LRU**, so the LRU baseline
is the real incumbent rather than a strawman. If GPU access appears, spend it
calibrating the cost model (especially `batch_decode_coeff`), not on a
reimplementation.

---
