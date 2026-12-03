<p align="center">
<img width="240" height="240" src="maara-logo.png" />
</p>

# Serve the Task, Not the Request

**Task-level scheduling for agentic LLM inference.** RIT Computer Science
capstone (2261). Advisor: Prof. Mustafa Rafique.

📄 **[Project report (PDF)](docs/paper/capstone_report.pdf)** · 🖼️ **[Poster (PDF)](docs/paper/poster.pdf)**

[![Poster](docs/paper/poster.png)](docs/paper/poster.pdf)

## The question

Agents reach an answer through a chain of dependent LLM calls, but inference
servers such as vLLM and Ollama schedule every call on its own, first come,
first served (FCFS). Should the server schedule the *task* instead, and how
much does it need to know to do it well?

We built **MAARA**, a five-role software engineering agent, and traced it on
HumanEval with `qwen2.5-coder:7b` and `llama3.2` on local Ollama. We added
real Claude Code and Codex sessions from the public
[TraceLab](https://github.com/uw-syfi/TraceLab) dataset (CC BY 4.0), then
replayed both workloads in a continuous-batching engine where only the
scheduler changes. Every hypothesis was registered before its run, and the
headline tests were scored once on held-out data.

## Results

- **Serving the task wins on our agent.** Oldest-task-first (program-level
  FCFS) beat FCFS on p95 task latency in **72 of 80** held-out settings and
  lost none. It cut tail latency by 17–36% at batch sizes 2 and 4.
- **Knowing more didn't help.** LSF (even with perfect output lengths), EDF,
  SJF, hint priority and PLAS beat oldest-task-first in **0 of 80** settings.
  Ski-rental KV retention never beat keeping everything.
- **On real sessions, fairness breaks.** Their task sizes vary far more (CV
  1.53 vs 0.61), and oldest-task-first raised p95 slowdown up to **8.8×**
  FCFS's. In an exploratory study, the penalty starts near a size spread of
  0.6.
- **Group-then-share** keeps a task's first Q = 3 calls together, with Q set
  by a Gittins index. It stayed below FCFS on both p95 latency (0.935×) and
  p95 slowdown (0.924×), and missed its strictest pre-registered test by one
  setting.

All numbers: [docs/FINAL_SUMMARY.md](docs/FINAL_SUMMARY.md).

## Layout

| path | contents |
|---|---|
| `maara/` | The agent pipeline. `orchestrator.run` is the entry point; `sandbox.py` defines what the agent may see |
| `simulator/` | Continuous-batching engine, cost model, scheduling and retention policies, trace replay |
| `experiments/` | Drivers, pre-registered scorers, figure scripts |
| `probes/` | **The only code that calls a live model.** Calibration and cache probes |
| `analysis/` | Reads traces and outcomes; calls nothing |
| `data/` | Committed measured traces and calibration. **Not regenerable** |
| `results/figures/` | Report figures. Other results are regenerable and gitignored |
| `docs/` | Report, poster, findings, decisions, open issues |

## Running

```bash
python3 -m venv venv
./venv/bin/pip install -e '.[sim,dev]'   # simulator + tests; no GPU or model server
./venv/bin/pip install -e '.[agent]'     # adds the agent pipeline (needs Ollama)

make help          # every task
make test          # full test suite
make figures-m3    # report figures -> results/figures/m3
./venv/bin/python -m simulator.engine --scheduler lsf --retention ski-rental --kv-mb 512
```

Targets that call a live model (`calibrate`, `probe-cache`, `probe-batch`,
`collect`) take hours and need `CONFIRM=1`. Every simulator constant is
labelled MEASURED or PLACEHOLDER (`CostModel.provenance()`).

## Docs

| file | contents |
|---|---|
| [docs/paper/](docs/paper/) | Final report and poster |
| [docs/FINAL_SUMMARY.md](docs/FINAL_SUMMARY.md) | Every result with exact numbers |
| [docs/TOUR.md](docs/TOUR.md) | One run end to end |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Components and the rules they obey |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Design decisions and pre-registrations |
| [docs/FINDINGS.md](docs/FINDINGS.md) | Full measurement log, including retractions |
| [docs/OPEN_ISSUES.md](docs/OPEN_ISSUES.md) | What is unvalidated or known wrong |

## Limitations

Results come from replaying measured traces, not a live GPU deployment. Costs
are measured on an Apple M3 Pro with Ollama or estimated from public
benchmarks. The RTX 5060 Ti profile is simulated (DECISIONS §34). The
real-session held-out sets share one TraceLab user pool. The stored config
label `single_agent` means the full pipeline; `trace_loader.config_label`
maps it for display.

## Authors

**Tabrez Mohamed** — tm3578@rit.edu
**Aparnaa Senthilnathan** — as1567@rit.edu
**Ashish Ubale** — au9332@rit.edu

Rochester Institute of Technology
