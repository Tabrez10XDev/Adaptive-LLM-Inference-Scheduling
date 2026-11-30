<p align= "center">
<img width="300" height="300" src="maara-logo.png" />
</p>
<p align="center">
    <img src="https://img.shields.io/badge/Python-3.13%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.13+">
    <img src="https://img.shields.io/badge/Ollama-Local%20LLMs-000000?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama">
    <img src="https://img.shields.io/badge/ChromaDB-Vector%20Store-F97316?style=for-the-badge" alt="ChromaDB">
    <img src="https://img.shields.io/badge/Pytest-Testing-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" alt="Pytest">
    <img src="https://img.shields.io/badge/RAG-Semantic%20Retrieval-10B981?style=for-the-badge" alt="RAG Semantic Retrieval">
    <img src="https://img.shields.io/badge/Multi--Agent-Orchestration-8B5CF6?style=for-the-badge" alt="Multi-Agent Orchestration">
</p>

# Adaptive LLM Inference Scheduling

A workflow-aware controller for LLM serving, and the multi-agent coding
assistant used to generate a realistic workload for it.

The serving question: agent workflows make many dependent LLM calls, so the
server's decisions about **which waiting request runs next** and **which KV
prefixes to keep** could shape end-to-end task latency. The project tests two
textbook mechanisms against simple baselines, in a trace-driven
continuous-batching simulator:

1. **KV retention**: ski-rental, deterministic and learning-augmented, with
   rent derived from what an eviction actually costs its victim rather than
   from a tuned constant.
2. **Scheduling**: least-slack-first (LSF) over the workflow DAG, with an
   output-length estimator.

**What came out** (detail in `docs/FINDINGS.md`):
- **The result that holds is program-level ordering.** `program-fcfs` runs
  the oldest *workflow's* requests first. On a sealed test set it cuts p95
  task latency against request-level FCFS by 17–36% at batch 2–4 at load
  1.0, and by up to 40% in overload. It is never worse in 80 cells, and its
  gain fades by batch 16 (§33).
- **Both textbook mechanisms are negative results.** LSF never beats
  `program-fcfs`, even with oracle output lengths, and neither does SJF
  (§33). Nor do Autellix's least-attained-service rule (PLAS) or deadline
  rules given each task's size (§40). Ski-rental never beats keep-all: at MAARA's 1x context recompute is
  under 1% of makespan, and at 8x it recomputes more for no gain (§24, §35).
- **These conclusions hold across batching costs from 0.03 to 0.841,** on
  measured Mac costs and on a simulated RTX 5060 Ti. The simulated GPU uses
  measured G1 rates plus public batching data, and is a sensitivity analysis,
  not a GPU measurement (§36–38).
- **On real agent traces the picture splits.** On public TraceLab Claude Code
  and Codex sessions (uw-syfi/TraceLab, CC BY 4.0), task sizes are heavy-tailed (CV 1.53, against MAARA's 0.61).
  `program-fcfs` still cuts tail latency, but it multiplies p95 slowdown by up
  to 8.8×, because short turns wait behind long ones. Size-aware rules fix
  slowdown, but at a latency cost (§41).
- **Three pre-registered hybrids.**
  - Program-level Gittins with a tail guard failed (§42).
  - A CV-triggered switch was a no-go on development data.
  - **Group-then-share** keeps a program's first Q requests together and then
    shares. On a fresh sealed set it beats FCFS on p95 latency (0.935×) and
    p95 slowdown (0.924×), and is identical to `program-fcfs` on MAARA. It
    misses its pre-registered test against `program-fcfs` by one cell (§43).
- **When grouping wins** (development data, §44): grouping's mean-slowdown
  penalty starts at a task-work CV of about 0.6. Group-then-share stays at
  par with FCFS from work CV 0.5 to 1.9.

**Start here:** `docs/FINAL_SUMMARY.md` has every result with exact numbers.
`docs/POSTER_BRIEF.md` is the poster version.

The workload is **MAARA**, a five-role repair pipeline (issue parser →
evaluator → retriever → coder → test runner/debugger) running HumanEval tasks
against `qwen2.5-coder:7b` and `llama3.2` on local Ollama. Agent workflows are
the interesting case because they have structure a general-purpose scheduler
cannot see: repeated prefixes, known successors, and gaps where a prefix sits
idle but will be needed again.

Every constant in the simulator carries a **MEASURED** or **PLACEHOLDER**
label, printed by `CostModel.provenance()`. That discipline is the point: the
first version of this work was built on constants that turned out to be wrong.

---

## Layout

The split is by **provenance** — what can be regenerated and what cannot.

| path | what it is |
|---|---|
| `maara/` | The agent pipeline. `orchestrator.run` is the entry point |
| `maara/agents/` | The seven role agents |
| `maara/sandbox.py` | The one definition of what the coding agent may see and touch |
| `maara/tracing.py` | One JSONL row per LLM call, plus a prompt sidecar |
| `simulator/` | Engine, workload model, scheduling and retention policies, trace replay |
| `probes/` | **The only code that calls a live model server.** Calibration and cache probes |
| `analysis/` | Reads traces and outcomes, writes numbers and figures. Calls nothing |
| `experiments/` | Runnable drivers: trace collection, the retention grid |
| `data/` | Committed measured inputs. **Not regenerable** |
| `results/` | Regenerable output. Gitignored except figures |
| `docs/` | Architecture, decisions, findings, open issues |
| `archive/` | Retired code, with reasons. Do not import |

---

## Running things

`make help` lists every task. Offline targets are safe to run anytime; the
three that call a live model require `CONFIRM=1`, because starting one by
accident costs hours.

```bash
make test          # full test suite (~400 tests, ~2-3 min)
make analyze       # trace stats + figures for both trace sets
make pass-at-1     # pass@1 per configuration from the committed outcomes
make grid          # retention x scheduler grid (quick mode)
make check-traces  # verify every committed trace stayed in its sandbox

make calibrate   CONFIRM=1   # re-measure rates and prompt sizes
make probe-cache CONFIRM=1   # probe Ollama's prompt cache
make collect     CONFIRM=1   # run HumanEval and collect a trace
```

Direct invocation works too, and every module takes `--help`:

```bash
./venv/bin/python -m simulator.engine --scheduler lsf --retention ski-rental --kv-mb 512
./venv/bin/python -m experiments.run_retention_grid --scales 1,8 --seeds 5
```

---

## Where the findings live

| Question | File |
|---|---|
| What is this made of, and what rules do the parts obey? | `docs/ARCHITECTURE.md` |
| Why is it built this way? What must not be silently revised? | `docs/DECISIONS.md` |
| What did the measurements actually show? | `docs/FINDINGS.md` |
| What is unvalidated, unknown, or known to be wrong? | `docs/OPEN_ISSUES.md` |
| How does one run flow end to end? | `docs/TOUR.md` |
| What is being worked on now, and what is next? | `docs/ROADMAP.md` |
| All results in one place, with exact numbers | `docs/FINAL_SUMMARY.md` |
| Poster content and figure captions | `docs/POSTER_BRIEF.md` |
| Report and poster figures | `results/figures/m3/` |

Earlier workload results, with detail and caveats in `docs/FINDINGS.md`:

- The reusable prefix at HumanEval scale is **small** — median 4 tokens, 13.7%
  of prompt tokens. A further ~24% of prompt tokens are repeated but
  unreachable by a prefix cache, because they recur out of order.
- Retention starts to matter at **2000–4000 token contexts**, not at the scale
  MAARA actually runs at. The mechanism is real; the workload has to be big
  enough for it to pay.
- Reordering prompts to put shared content first **backfired**: ordering by
  role coverage destroyed coder→coder reuse (7,626 → 703 tokens). The correct
  principle is to order by **volatility**, not by how many roles share a block.
- Ollama *does* do prefix caching, and `prompt_eval_count` hides it. An earlier
  "zero cache hits" conclusion was an artefact of a count-based detector.

---

## Setup

Requires Python 3.13+ and, for anything that calls a model,
[Ollama](https://ollama.com) running locally.

```bash
python3 -m venv venv
./venv/bin/pip install -e '.[sim,dev]'       # simulator + tests; no GPU needed
./venv/bin/pip install -e '.[agent]'         # adds the agent pipeline

ollama pull qwen2.5-coder:7b                 # issue parser, debugger, coder  (4.7GB)
ollama pull llama3.2                         # evaluator, coder in llama configs  (2.0GB)
ollama pull nomic-embed-text                 # RAG embeddings  (274MB)
```

Dependencies are pinned in `pyproject.toml`. The `sim` extra is stdlib plus
numpy and matplotlib and must stay that way — the simulator has to run on a
machine with no GPU and no model server, which is how the results above are
reproduced.

---

## Pipeline configurations

These are the four arms in the committed results. **The stored label
`single_agent` is a misnomer**: it is the full pipeline with both RAG and the
evaluator gate. The only ablation gates in the orchestrator are
`config != "hetero_no_rag"` and `config != "hetero_no_sentinel"`, so
`single_agent` trips neither. The stored strings are kept as written because
they appear in committed data; `simulator.trace_loader.config_label` maps them
to honest display names.

| stored | displayed | RAG | Sentinel | coder model | pass@1 (zero-shot) |
|---|---|---|---|---|---|
| `single_agent` | `full_pipeline` | yes | yes | qwen2.5-coder:7b | 86.7% |
| `hetero_no_rag` | `no_rag` | no | yes | qwen2.5-coder:7b | 93.3% |
| `hetero_no_sentinel` | `no_sentinel` | yes | no | llama3.2 | 60.0% |
| `homo_llama3` | `llama3_only` | yes | yes | llama3.2 | 46.7% |

`n=15` tasks per arm. `hetero` is a fifth, undocumented label: it is
`orchestrator.run`'s default and trips neither gate, so it behaves as
`full_pipeline`.

---

## Known issues

See `docs/OPEN_ISSUES.md` for the full list. The two that bite soonest:

- **`simulator/ollama_cache.py` is validated per role, not uniformly.** Its
  rule is read from llama.cpp's source (`f_keep < 0.5`) and was frozen before
  held-out testing (`docs/DECISIONS.md` §19). Held-out hit recall is 81% and
  80% (`docs/FINDINGS.md` §22), with every miss in `issue_parser`
  (`docs/OPEN_ISSUES.md` §24). Quote accuracy per role.
- **Every measured cost is a Mac + Ollama + Metal cost**, except the RTX 5060 Ti's
  G1 prefill/decode rates. The card failed (Xid 79) before its batching
  coefficient could be measured, so GPU results are simulated
  (`docs/DECISIONS.md` §34, `docs/GPU_TODO.md`).
- **The committed traces were collected without an output limit.** One
  `issue_parser` call in the sealed `final_qwen` trace generated 40,960 tokens
  over 26 minutes; that task is excluded from the simulator runs on that set
  (`docs/DECISIONS.md` §31). Future collections cap `issue_parser` at 4,608
  tokens (`maara/output_limits.py`, `docs/DECISIONS.md` §32).

---

## Authors

**Tabrez Mohamed** — tm3578@rit.edu
**Aparnaa Senthilnathan** — as1567@rit.edu
**Ashish Ubale** — au9332@rit.edu

Rochester Institute of Technology
