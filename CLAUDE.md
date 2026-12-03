# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Master's capstone, "Adaptive LLM Inference Scheduling". It is a trace-driven simulator for two mechanisms: ski-rental KV-cache retention, and least-slack-first scheduling over a workflow DAG. The workload is **MAARA**, a multi-agent coding pipeline run against local Ollama. `README.md` has the overview and `docs/ARCHITECTURE.md` has the detail.

## Commands

Everything runs through `./venv/bin/python` (Python 3.13+). Setup: `./venv/bin/pip install -e '.[sim,dev]'`, plus `.[agent]` for the pipeline.

```bash
make test                                  # full suite (testpaths = tests/)
./venv/bin/python -m pytest tests/simulator/test_x.py::test_name -q   # single test
make analyze | pass-at-1 | grid | check-traces   # offline, safe anytime
./venv/bin/python -m simulator.engine --scheduler lsf --retention ski-rental --kv-mb 512
```

`make calibrate`, `probe-cache`, `probe-batch` and `collect` call a live Ollama and can run for hours, so the Makefile requires `CONFIRM=1`. Never pass it without being asked. Every module takes `--help`.

Background jobs: wrap every long or background run in `caffeinate -i` (e.g. `caffeinate -i ./venv/bin/python -u -m ...`, or `caffeinate -i -w <pid>` for one already running). Otherwise the Mac idle-sleeps and the job silently pauses. Closing the lid on battery still sleeps it.

## Architecture

- **Provenance split.** `data/` holds measured inputs and is **not regenerable**, so never regenerate or overwrite committed traces. `results/` is regenerable and gitignored except figures. `probes/` is the **only** code allowed to call a live model, and `analysis/` calls nothing. Retired code was deleted (it is in git history); the `archive/` entries in `maara/sandbox.py` and `analysis/check_trace_clean.py` stay because the committed traces were collected while it existed.
- **Dependency split.** The `sim` extra is stdlib + numpy + matplotlib only. The simulator must run with no GPU and no model server, so don't add ML or serving dependencies to it. Agent dependencies (`ollama`, `chromadb`) belong to the `agent` extra.
- **Engine must stay concurrent.** `simulator/engine.py` is a continuous-batching engine with a shared KV budget. An earlier version processed one request at a time, so "rent" was always zero and retention could show no effect. Any change that drifts toward serial execution defeats the project.
- **Oracle fields are off-limits to online policies.** `Node.next_reuse_node`, `next_reuse_gap_s` and `critical_path_remaining` contain the future. They exist for offline Belady/OPT and for building the noisy hint given to the learning-augmented variant. An online policy reading them directly invalidates the comparison.
- **Constants carry provenance.** Every cost constant is labelled MEASURED or PLACEHOLDER (`CostModel.provenance()`). Costs live in a named hardware profile, and every finding so far is a Mac result. The target GPU is a single RTX 5060 Ti with 16 GB, and that is the ceiling.
- **Trace labels.** The stored config label `single_agent` is a misnomer for the full pipeline. Keep the stored strings, because committed data uses them, and map them for display with `simulator.trace_loader.config_label`.

## Rules that are easy to violate

- **Sealed test set** (DECISIONS §26). `final_qwen` and `final_llama` live in `SEALED_TRACE_SETS`, deliberately outside `TRACE_SETS`. `resolve_trace_set` refuses them unless `MAARA_POLICIES_FROZEN=<freeze commit>` is set. That commit must precede the first run on the set. Don't set it to get past the error. Freeze the policies in a commit first.
- **Frozen Ollama cache rule v2** (`simulator/ollama_cache.py`, DECISIONS §19). Don't tune it. Validate with `make validate-cache TRACE=<held-out>`, which uses frozen defaults and no fitting.
- **`docs/DECISIONS.md` §3 is locked by the user**: do not silently revise it. §8 lists fixed bugs not to reintroduce. Section numbers across the docs are intentionally non-sequential, so don't renumber them.
- **Paired comparisons use common random numbers** (§24), and every experiment writes a run manifest. A calibration mismatch blocks the run (§25).
- **Sandbox.** `maara/sandbox.py` is the single definition of what the coding agent may see. `make check-traces` verifies the committed traces stayed inside it.

## Where to look

The project is complete; no experiments remain. `docs/FINAL_SUMMARY.md` has every result, `docs/FINDINGS.md` the full measurement log, `docs/OPEN_ISSUES.md` what is unvalidated or known wrong, and `docs/TOUR.md` one run end to end. When a result changes, update FINDINGS and OPEN_ISSUES rather than leaving the docs stale.
