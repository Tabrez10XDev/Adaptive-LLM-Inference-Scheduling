# Poster brief: Adaptive LLM Inference Scheduling (RIT Master's capstone)

**For:** an agent designing the project poster. You may not have repo access, so everything you need is in this file plus the figure PNGs listed in §5.
**Status:** final (2026-11-23). All experiments are done and committed (`8464e3d`, branch `milestone-2`). No numbers are pending.
**Source of truth:** `docs/FINDINGS.md` (cited as §N) and `docs/DECISIONS.md` (D§N). Every number here comes from them. **Do not invent, round differently or recompute numbers.**

---

## 0. How to use this brief

### Owner inputs to confirm before designing (defaults in bold)
| input | default | note |
|---|---|---|
| Size and orientation | **48 × 36 in, landscape** | Use A0 only if the venue says so |
| Template | **RIT branding if the department requires a template; otherwise a clean custom design** | Ask the owner |
| QR code to the repo | **Leave a placeholder box** | Only link it if the owner confirms the repo is public: `github.com/Tabrez10XDev/Multi-Agent-Automated-Repair-and-Refinement-Assistant` |
| Advisor / sponsor / course line | **Placeholder** "Advisor: ⟨name⟩" | Ask the owner |
| Event name and date | **Placeholder** | Ask the owner |

### Authors (from the repo README)
Tabrez Mohamed (tm3578@rit.edu) · Aparnaa Senthilnathan (as1567@rit.edu) · Ashish Ubale (au9332@rit.edu). Rochester Institute of Technology.

### Files the owner attaches with this brief
`fig1_headline.png`, `fig7_tracelab.png`, `fig8_size.png`, `fig10_cv.png`, `fig11_e5_cells.png`, and optionally `fig2_league.png`, `fig4_retention.png` and `fig9_qfrontier.png`. They live in `results/figures/m3/`, each as a 200-dpi PNG plus a vector PDF. **Use the PDFs for print.**

---

## 1. The poster in 30 seconds

### Title
- **Recommended:** **Adaptive LLM Inference Scheduling**, with the subtitle *"Schedule the program, not the request, until task sizes get heavy-tailed."*
- **Alternative 1:** *When Does Workflow-Aware Scheduling Help Agentic LLM Serving?*
- **Alternative 2:** *Agents Are Programs: What Actually Cuts Latency When Serving Multi-Agent LLM Workloads*

### One-sentence claim (the biggest text after the title)
> Serving each agent workflow's requests oldest-workflow-first cuts p95 latency by 17–36% when task sizes are even. On real, heavy-tailed agent traces it makes short tasks wait up to 8.8× longer. The spread of task work, past a CV of about 0.6, tells you which regime you are in.

### Three takeaways (the conclusions panel)
1. **Program-level ordering is the lever.** On MAARA's sealed test set, `program-fcfs` beat request-level FCFS (the vLLM/Ollama default) in **72 of 80** cells and was worse in **none**. Least-slack-first and ski-rental KV retention, the two textbook mechanisms we set out to test, never beat simple baselines.
2. **Heavy tails flip the verdict on fairness.** On public Claude Code and Codex traces, grouping still cuts tail latency, but it multiplies p95 slowdown by up to **8.8×**. The penalty switches on at a **work CV of about 0.6**.
3. **The best hybrid we tested, group-then-share, is at par with FCFS on held-out data** (p95 latency 0.935×, slowdown 0.924×) and identical to `program-fcfs` on MAARA. It misses its pre-registered test against `program-fcfs` **by one cell**. No rule we tested gets both gains at once.

### Big-number callouts (one per panel, large type)
| number | label | status |
|---|---|---|
| **72 / 0 / 8** | cells better / worse / tied, `program-fcfs` vs FCFS, p95 latency (§33) | sealed |
| **−17% to −36%** | p95 latency cut at operating load (load 1.0), batch 2–4 (§33) | sealed |
| **up to 8.8×** | p95 slowdown of `program-fcfs` vs FCFS on real agent traces in overload (§41, E1) | sealed |
| **0.935× / 0.924×** | group-then-share vs FCFS: p95 latency / p95 slowdown (§43, E5) | sealed |
| **work CV ≈ 0.6** | where grouping's mean-slowdown penalty begins (crossover at 0.59) (§44) | dev, exploratory |
| **< 1% → 6.8%** | recompute share of makespan: MAARA context vs real agent contexts; keep-all still wins (§24, §41 E3) | sealed |

---

## 2. Layout blueprint (48 × 36 in landscape, three columns)

**Title band** (full width, about 5 in): the title, subtitle, authors, RIT logo, and a QR placeholder on the right.

**Column 1, "Why and how"** (about 15 in wide):
- **A. Agents are programs** (problem and question), about 90 words.
- **B. Approach** (the method diagram from §4), about 60 words around the diagram.
- **C. Built to be believed** (rigor checklist), 5 short bullets.

**Column 2, "What we found"**:
- **D. Result 1, MAARA: order by program** (fig1 plus a mini table of losing rules), about 80 words.
- **E. Result 2, real agent traces flip slowdown** (fig7 panel (a), or fig8), about 80 words.
- **F. Retention, the other mechanism** (2 numbers and one sentence; optionally fig4 small), about 40 words.

**Column 3, "Fixing it, and knowing when"**:
- **G. Result 3, three hybrids under pre-registration**: a timeline strip (E4 ✗ → switch ✗ → GTS ≈) plus the E5 bar chart (§5.2) or fig11, about 90 words.
- **H. Result 4, when does grouping win?** (fig10), about 60 words.
- **I. Takeaways**: the 3 bullets from §1.
- **J. Limitations and what's new**: 2 short lists.
- **Footer strip**: 4–6 references, acknowledgments and the QR.

**Word budget:** about 700–900 words in total. Viewers should get the story from the title, the claim, the big numbers and figure captions alone.

**Type sizes (48 × 36):** title 100–120 pt; subtitle 54–60 pt; panel headers 48–54 pt; body 28–32 pt; captions 22–24 pt. Nothing under 20 pt.

**Colours:** reuse the figure palette so the text matches the plots:
- `program-fcfs` **#2a78d6** (blue);
- FCFS **#6b6b67** (grey);
- group-then-share (gts) **#c2410c** (burnt orange);
- better **#2f7bd9**;
- worse **#d9622b**;
- ink #1f1f1e, muted #6b6b67, grid #e4e3df.

If using RIT orange for the banner, keep it out of the plot areas so it doesn't clash with "worse".

**Status tags:** put a small tag on every result panel. **SEALED** means a held-out test set run once after the policies were frozen. **DEV · EXPLORATORY** means development data. Panels D, E, F and G are SEALED; H and the optional fig9 are DEV.

---

## 3. Panel copy, ready to paste (trim to fit, but keep every number exact)

**A. Agents are programs.**
An LLM agent is not one request. It is a *program*: a chain of dependent LLM calls with tool and test steps in between. Servers like vLLM and Ollama schedule *requests* first-come-first-served, so they cannot see that structure. We asked whether serving infrastructure should exploit it, testing two textbook ideas:
- **least-slack-first scheduling** over the workflow graph;
- **ski-rental KV-cache retention**, a rent-or-buy decision on whether to keep a finished call's cache.

We also tested simpler program-level baselines.

**B. Approach.**
- **Real runs, then simulation.** We built **MAARA**, a multi-agent code-repair pipeline (issue parser → evaluator → retriever → coder → tests/debugger) on HumanEval, and recorded real runs against local Ollama (qwen2.5-coder:7b, llama3.2).
- **Second workload.** Public **TraceLab** traces of real Claude Code and Codex sessions.
- **The simulator.** Both workloads are replayed in a **trace-driven continuous-batching simulator** with a shared KV-cache budget, under controlled load.
- **Costs.** Every cost is labelled measured (Apple M3 Pro) or simulated (a 16 GB RTX 5060 Ti, from public data).

**C. Built to be believed.**
- Every hypothesis was pre-registered and committed before its run.
- Sealed held-out test sets are locked in code until the policies are frozen, then run once.
- Seeds are paired across policies (common random numbers); 20 seeds per cell on sealed sets.
- Online policies cannot read future information (an enforced oracle ban).
- Independent re-scoring by a separate agent reproduced every headline number.

**D. Result 1: order by program, not by request.** *(SEALED)*
`program-fcfs` serves the oldest *workflow's* requests first.
- On the sealed set (2 coder models × 4 batch sizes × 10 loads, 20 paired seeds) it beat FCFS on p95 latency in **72 of 80 cells** and was **never worse**.
- At operating load it cut p95 by **17–36%** at batch 2–4: qwen −28% / −17%, llama −36% / −28%. The best overload cell is −40%.
- **No smarter rule beat it** (cells better / worse / tied):
  - least-slack-first, 0/61/19;
  - LSF with *perfect* output-length knowledge, 0/63/17;
  - EDF, 0/59/21;
  - shortest-job-first, 0/68/12;
  - static client priorities, 0/67/13;
  - Autellix's PLAS, 0 better of 80.

**E. Result 2: real agent traces flip the verdict on slowdown.** *(SEALED)*
- **Size spread.** Real Claude Code and Codex turns vary far more in size than MAARA's tasks: lone-replay CV **1.53** against **0.61**.
- **Latency.** Grouping still wins on tail latency, by up to −72% in overload. That came in 12 of 30 cells, short of the 15 we pre-registered.
- **Slowdown.** It multiplies p95 slowdown by up to **8.8×**, because short turns wait behind a long turn whose rounds are kept together.
- **Size-aware rules** (PLAS, LSF, EDF) fix slowdown in 17–18 of 30 cells but give back latency.
- **The best rule now depends on the metric.**

**F. KV retention: keep everything.** *(SEALED)*
- At MAARA's context sizes, recompute is **under 1%** of makespan, so retention cannot move latency.
- At real agent context sizes it reaches **6.8%**. Even there, keeping all blocks beats every early-release policy, ski-rental included.
- That holds on recompute in 8 of 8 settings and on p95 in 7 of 8.

**G. Result 3: three principled hybrids, pre-registered.** *(SEALED)*
1. **Program-level Gittins with a tail guard. ✗**
   - Under overload its age guard turned it back into `program-fcfs`.
   - It ran at about 7× FCFS's slowdown.
2. **A Kleinrock switch,** `program-fcfs` until the task-size CV passes 1.1, then FCFS. **✗ on development data.** Its warm-up was too long.
3. **Group-then-share (GTS): ≈ at par with FCFS.**
   - **The rule:** each turn keeps oldest-program priority for its first Q requests, then joins FCFS.
   - **Q comes from a frozen prior:** Q = 3 on TraceLab, ∞ on MAARA.
   - **On a fresh sealed set** (160 turns, 20 seeds) GTS beat FCFS on both p95 latency (**0.935×**) and p95 slowdown (**0.924×**), and removed `program-fcfs`'s 7× slowdown blow-up at batch 4/8.
   - **It is identical to `program-fcfs` on MAARA.**
   - **It failed its test against `program-fcfs`:** worse in **3** batch-2 cells, where 2 were allowed. It also gives up much of the latency gain (1.87× `program-fcfs`'s p95).

**H. Result 4: when does grouping win?** *(DEV · EXPLORATORY)*
- **Setup.** Five sets of real agent turns with the **same mean work** (about 190 s per turn) and work CV from **0.50 to 1.91**.
- **Slowdown.** Grouping's mean-slowdown penalty rises at every step: 0.84× → 1.26× → 2.93× → 3.04× → 7.30× FCFS. It **crosses 1 at a work CV of 0.59**.
- **Mean latency.** It first crosses 1 near **CV 0.94**, roughly where Kleinrock's FCFS-vs-processor-sharing theory puts it (C² = 1). The curve is not clean.
- **Robust results.** GTS stays at par with FCFS at every level (0.92–1.00×), and grouping's p95-latency gain survives at every level (0.62–0.81×).

**I. Takeaways.** Use the three bullets in §1.

**J1. Limitations.**
- **Simulation, not hardware.** Costs are measured on a Mac or simulated for a GPU from public data. There are no real-GPU measurements.
- **Two workloads, one model's rates.** TraceLab KV reuse across a person's turns is not modelled.
- **Reused data.** The TraceLab tests reuse one user pool (three sealed tests).
- **Result 4 is on development data** at a single batch size.

**J2. What's new (honest).**
- **Program-level scheduling is prior work** (Parrot, Autellix). Our contribution:
  1. an independent, pre-registered replication on two workloads, one built ourselves and one public real-agent;
  2. showing *when* it fails: heavy-tailed sizes, with the mechanism, and the work-CV ≈ 0.6 threshold;
  3. three hybrids tested under pre-registration, reported with their failures;
  4. a reusable evaluation method: sealed sets, frozen policies, paired seeds, independent re-scoring.

**Footer: what we'd do next.**
- Choose the grouping depth Q per batch size, tested on fresh held-out traces.
- Validate on a real GPU.
- Model KV reuse across turns.

---

## 4. Method diagram spec (column 1, panel B)

Draw this as a left-to-right flow. The Mermaid below is for structure only; restyle it to match the poster.

```mermaid
flowchart LR
  subgraph W[Workloads]
    M[MAARA multi-agent coder<br/>HumanEval, local Ollama<br/>qwen2.5-coder:7b, llama3.2] --> T1[(Recorded traces<br/>one row per LLM call)]
    P[TraceLab public traces<br/>real Claude Code + Codex sessions] --> T2[(Adapter: one user turn<br/>= one program)]
  end
  T1 --> S
  T2 --> S
  C[Cost profiles<br/>MEASURED: Apple M3 Pro<br/>SIMULATED: RTX 5060 Ti 16 GB] --> S
  S[Trace-driven simulator<br/>continuous batching + shared KV budget<br/>Poisson re-timed arrivals] --> R[p95 latency · p95 slowdown<br/>recompute · per cell]
  Pol[Policies<br/>FCFS · program-fcfs · LSF · EDF · SJF · PLAS<br/>Gittins · switch · group-then-share<br/>keep-all · LRU · ski-rental · evict-now] --> S
  G{{Freeze gate:<br/>pre-registered, sealed sets<br/>run once}} -.-> S
```

**Annotations to place on the diagram:**
- **The engine runs requests concurrently.** An earlier serial version made cache "rent" always zero, which is why concurrency matters.
- **Every cost constant is labelled MEASURED or PLACEHOLDER.**

**The experimental grid:**
- batch size {2, 4, 8, 16} × 10 load levels (0.5–2.0);
- 20 paired seeds on sealed sets, 5 on dev.

---

## 5. Figures

### 5.1 Which to use, with poster captions

| fig | panel | shows | poster caption (≤ 35 words) | tell viewers | status |
|---|---|---|---|---|---|
| **fig1_headline** | D | p95 change of `program-fcfs` vs FCFS against load, one line per batch size, for both coder models | "Oldest-workflow-first vs first-come-first-served on the sealed test set. Below zero is better. It is never significantly worse; the gain shrinks as batches grow." | "Bigger batches drain the queue that ordering acts on." | SEALED |
| **fig7_tracelab** | E | TraceLab vs MAARA: latency and slowdown change by load, rule counts, size distributions. Dense: **crop to panel (a)** if space is short | "Same rule, real agent traces: latency still improves, but slowdown explodes under load." | "Short turns get stuck behind long ones." | SEALED |
| **fig8_size** | E (alt) | mean slowdown by task-size fifth, five rules, MAARA vs TraceLab | "Who pays? On real traces, grouping hurts every size but the largest; the smallest tasks wait about 2× longer than under FCFS." | Smallest fifth: 7.28 vs FCFS 3.37 at load 1.5 | DEV |
| **fig11_e5_cells** | G | group-then-share per cell: vs FCFS (latency, slowdown) and vs `program-fcfs` (slowdown); failing cells in orange | "Group-then-share on a fresh sealed set: at or below FCFS almost everywhere; worse than `program-fcfs` in three batch-2 cells (orange), one more than allowed." | Point at the 3 orange batch-2 dots. **Dense:** prefer the bar chart in §5.2 and keep fig11 for a handout | SEALED |
| **fig10_cv** | H | `program-fcfs`/FCFS mean slowdown and mean latency vs CV of task work (log y) | "When does grouping win? Its slowdown penalty starts at a work CV of about 0.6 and reaches 7× by 1.9." | "Measure your workload's size spread before choosing a scheduler." | DEV |
| fig2_league (opt.) | D | better/worse/tied counts vs `program-fcfs` for every rule | "No smarter rule beats oldest-workflow-first." | | SEALED |
| fig4_retention (opt.) | F | recompute and p95 for keep-all / ski-rental / evict-now at 1× and 8× context | "Keeping every cached block wins; ski-rental only adds recompute." | | SEALED / dev |
| fig9_qfrontier (opt.) | H | latency/slowdown frontier as the grouping depth Q goes from 0 (FCFS) to ∞ (`program-fcfs`) | "A little grouping beats FCFS on both metrics; the best depth depends on batch size." | | DEV |

**Footer on every result figure:** *Simulated. Costs measured on Apple M3 Pro / Ollama, or simulated for a 16 GB RTX 5060 Ti from public data; not GPU measurements.*

### 5.2 Two simple charts to build from numbers (cleaner than the dense figures)

**Chart 1, panel G: "Who wins on held-out real agent traces?"** Grouped bars of the ratio to FCFS (FCFS = 1.0 drawn as a line), two groups (p95 latency, p95 slowdown), three bars each. Data: sealed set `sealed3`, 160 turns, 20 seeds, active-cell mean with 95% bootstrap interval:

| rule | p95 latency / FCFS | p95 slowdown / FCFS |
|---|---|---|
| `program-fcfs` (blue) | 0.652 [0.607, 0.720] | **3.530** [3.147, 3.817] |
| group-then-share (orange) | **0.935** [0.920, 0.952] | **0.924** [0.905, 0.946] |
| Kleinrock switch (grey, exploratory) | 0.962 [0.931, 0.993] | 0.979 [0.951, 1.005] |

**Message:** only GTS is below 1 on both, while `program-fcfs` buys latency at 3.5× slowdown. Use a log y axis or annotate the 3.53 bar.

**Chart 2, panel H, if fig10 is too small:** a 5-point line of the work CV of the set against `program-fcfs`/FCFS **mean slowdown**, with a horizontal line at 1:

| work CV | 0.50 | 0.74 | 0.99 | 1.46 | 1.91 |
|---|---|---|---|---|---|
| mean slowdown | 0.843 | 1.264 | 2.930 | 3.038 | 7.297 |
| mean latency | 0.750 | 0.829 | 1.043 | 0.880 | 1.533 |
| GTS p95 slowdown / FCFS | 0.984 | 0.930 | 0.953 | 0.917 | 1.001 |

**Annotations:**
- Mark the crossover at **CV 0.59**.
- Label the chart DEV · EXPLORATORY (batch 4, 5 seeds).

**Optional timeline strip (panel G).** Three boxes:
1. **E4, program-level Gittins + guard:** ✗ (guard collapses to oldest-first under load).
2. **Kleinrock switch:** ✗ on dev (warm-up too long).
3. **E5, group-then-share:** ≈ par with FCFS; misses its test against `program-fcfs` by 1 cell.

---

## 6. Full fact sheet (for poster text and Q&A; all exact)

### Setup
- **MAARA:** multi-agent code repair on HumanEval.
  - 4 LLM roles: issue parser, evaluator, coder, debugger. Plus RAG retrieval and a pytest stage.
  - Models: qwen2.5-coder:7b (the evaluator uses llama3.2; llama3.2 is also the alternative coder).
  - Fitting set `holdout_qwen`: 54 tasks. Sealed set `final`: the last 92 HumanEval problems (91 for qwen, one runaway call excluded before any result).
- **Measured on an Apple M3 Pro (Ollama/Metal):**
  - prefill 267.9 tok/s, decode 28.09 tok/s;
  - batching coefficient c = 0.841, so 8 concurrent streams decode only about 15% faster in total than one.
- **Batching law in the simulator:** a decode step takes 1 + (n−1)·c.
  - c ≈ 0.3 from public data for Ollama/llama.cpp (RTX 3060/3090);
  - c ≈ 0.03 for vLLM (L4).
  - Conclusions hold for every c from 0.03 to 0.841 (§36–38).
- **TraceLab v0.0.2** (uw-syfi, CC BY 4.0): real Claude Code and Codex sessions.
  - One user turn = one program; LLM rounds at qwen2.5-coder:7b rates, context capped at 32,768 tokens.
  - Users are split into dev and sealed by hash.
  - Sealed lone-replay CV 1.53 (MAARA 0.61); median 42.5 s, max 833.7 s.
- **Load axes:**
  - MAARA sealed (§33): "load 1.0" = 80% GPU busy.
  - All TraceLab work: load = arrival rate ÷ saturation throughput.
- **Active cell:** FCFS had a real choice in at least 5% of decisions. Ordering cannot matter in inactive cells.

### MAARA, sealed (§33; freeze `f4c889b`; 20 seeds; Mac costs)
- **`program-fcfs` vs FCFS, p95 latency:** 72 better / 0 worse / 8 tied of 80.
- **At load 1.0,** by batch 2 / 4 / 8 / 16:
  - qwen −28 / −17 / −8 / −1% (batch 16 n.s.);
  - llama −36 / −28 / −17 / −4%.
  - In seconds at batch 2: qwen −112.4 s [−145.8, −79.0], llama −267.4 s [−328.5, −206.2].
- **Best cells:** −38% (qwen), −40% (llama), both in overload.
- **Rules vs `program-fcfs`** (better / worse / tied of 80):
  - LSF 0/61/19;
  - LSF with oracle output lengths 0/63/17;
  - EDF 0/59/21;
  - hint priority 0/67/13;
  - SJF 0/68/12 (+5% to +34% worse at batch 2–4);
  - PLAS 0 better (worse in 59, §40);
  - task-sized deadlines: LSF/EDF still 0 better of 40.
- **Retention:**
  - At 1×, keep-all recompute is 0.7% of makespan.
  - Ski-rental ties keep-all on p95 and recomputes 4.1–6.7 s more.
  - The learning-augmented variant beat keep-all in 1 of 6 cells (−11.2 s), so R1 failed there.
  - At 8× context, evict-now is +222/+235/+241 s p95 (§24, §35).
  - Retention's break-even needs about 2,000–4,000 tokens of stable context; MAARA has 480.
- **Concurrency cap:** helps only at batch 16 (−10% to −33%); +3 to +6% worse in batch-4 overload (§34).
- **Task quality (pass@1):**
  - 75.0% (qwen coder) vs 48.9% (llama coder) on 92 unseen problems;
  - over 146 problems, 78.1% vs 54.1%, paired gap **+24.0 points [+15.0, +33.0]** (§28).

### TraceLab, sealed E1 / E3 (§41; freeze `9297ff0`; 80 turns; 20 seeds; simulated GPU, c = 0.3)
- **`program-fcfs` vs FCFS** (30 cells): p95 latency better in 12, worse in 0; p95 slowdown better in 0, **worse in 12**.
  - Latency: −12% to −72% in overload.
  - Slowdown: +163% to +638% (batch 4) and +192% to +779% (batch 8) from load 1.0, i.e. up to **8.8×**.
  - Bootstrap, active cells: latency 0.768, slowdown **4.11**.
- **Size-aware rules vs `program-fcfs`** on p95 slowdown: PLAS better in 17, LSF and EDF better in 18 (−49% to −92% from load 1.0). On latency, PLAS is worse in 12, LSF in 4, EDF in 7.
- **E3 retention:**
  - Keep-all recompute is **6.8%** of makespan at util 0.8 (585.6 s of 8,581 s).
  - Every early-release policy is worse on recompute in 8/8 settings and on p95 in 7/8: ski-rental +4.9 to +23.0 s, evict-now +902 to +2,050 s.
- **By size fifth** (dev, load 1.5, mean slowdown): the smallest fifth gets **7.28** under `program-fcfs` against **3.37** under FCFS.

### Hybrids
- **E4, program-level Gittins with a tail guard** (§42; sealed2, 40 turns, only 4 of 30 cells active): **failed.**
  - Slowdown wins vs `program-fcfs`: 3 (≥ 15 needed); active-cell ratio 0.964 [0.889, 1.025].
  - Why: the guard promoted tasks older than 290 s, and in overload every task qualifies. At load 2.0 (batch 4) slowdown was 71.1 against FCFS's 9.9.
- **Kleinrock switch** (D§39):
  - Rule: `program-fcfs` → FCFS when the online CV of requests per task reaches 1.1.
  - Dev **no-go** (the 30-task warm-up was 75% of a 40-turn run). It never switched on MAARA in 800 runs.
  - In E5 (exploratory) it switched in all 600 runs: K2 passes (0.962 / 0.979), K1 fails (0.619, 4 cells).
- **E5, group-then-share** (§43; sealed3: 160 turns, 1,279 rounds, 18 users, 18 of 30 cells active, 20 seeds, 27.7 h of compute):
  - **K1** vs `program-fcfs`, p95 slowdown: 0.555 [0.508, 0.629], but **3 cells beyond 1** (b2 at loads 0.60, 0.70, 1.50; 2 allowed) → **fails**.
  - **K2** vs FCFS: latency 0.935 [0.920, 0.952], slowdown 0.924 [0.905, 0.946] → **holds**.
  - **K3** identical to `program-fcfs` on MAARA → **holds**.
  - **K4** latency vs `program-fcfs`: 1.874 [1.700, 2.059] (reported).
  - **Headline: does not hold.**
  - An independent re-score reproduced every number to 3 decimals; K1 fails in 200 of 200 alternative bootstrap seeds.

  Key cells, p95 slowdown | p95 latency in seconds:

  | cell | FCFS | `program-fcfs` | GTS |
  |---|---|---|---|
  | b2, load 1.5 | 46.3 \| 7,422 | **28.3 \| 1,170** | 38.0 \| 6,172 |
  | b4, load 2.0 | **72.7** \| 11,111 | 531.8 \| 8,119 | 74.2 \| 10,948 |
  | b8, load 2.0 | **78.0** \| 11,012 | 576.9 \| 9,262 | 86.3 \| 11,277 |

### "When does grouping win?" (§44; DEV · EXPLORATORY)
- **A, work-CV sweep** (batch 4, 5 seeds; table in §5.2):
  - A1 holds (slowdown crossover at work CV 0.59);
  - A2 holds by its rule but weakly (first latency crossing at 0.94, not monotone);
  - A3 holds (GTS within 5% of FCFS at every level).
  - `program-fcfs`'s p95 latency is 0.62–0.81× FCFS at every level.
  - Caveats: 2–5 active cells of 10 per set; the CV of requests per turn moves with the CV of work.
- **B, Q sweep on dev3** (batches 2/4/8, 5 seeds), ratio to FCFS, p95 latency | p95 slowdown:

  | Q | all batches | batch 2 | batch 4 | batch 8 |
  |---|---|---|---|---|
  | 2 | 0.961 \| 0.848 | 0.930 \| 0.778 | 0.994 \| 0.949 | 1.013 \| 0.935 |
  | 3 (prior) | 0.921 \| 0.776 | 0.871 \| 0.706 | 0.985 \| 0.892 | 0.990 \| 0.848 |
  | 8 | 0.877 \| 0.824 | 0.732 \| 0.546 | 1.087 \| 1.214 | 1.052 \| 1.173 |
  | ∞ (`program-fcfs`) | 0.705 \| 2.302 | 0.590 \| 1.048 | 0.843 \| 4.075 | 0.871 \| 3.870 |

  - The predicted monotone trade-off **failed**: slowdown is U-shaped in Q.
  - The best Q depends on batch size: at batch 2, Q = 5 and 8 beat Q = 3 on both metrics. That matches where E5's K1 failed, but it is a post-hoc, dev-only reading.

### Cross-workload picture (`program-fcfs` / FCFS, active-cell mean)
| workload (CV of requests/turn) | mean latency | mean slowdown | p95 latency | p95 slowdown |
|---|---|---|---|---|
| MAARA holdout (≈ 0.4–0.6) | 0.889 | 0.977 | 0.834 | 1.214 |
| TraceLab dev3 (1.62) | 0.934 | 1.716 | 0.705 | 2.302 |
| TraceLab sealed3 (1.66) | 0.961 | 2.196 | 0.652 | 3.530 |

---

## 7. Hypothesis scorecard (compact table for the poster or a handout)

Every row was pre-registered and committed before its run, and is reported as it came out.

| test | prediction | verdict |
|---|---|---|
| S1 (MAARA, sealed) | `program-fcfs` never worse than FCFS | ✅ 72/0/8 |
| S2 (MAARA, sealed) | LSF not better than `program-fcfs` | ✅ 0/61/19 |
| H1–H4 | conclusions hold across batching costs (c = 0.03–0.841) | ✅ every pass |
| R1 | retention variants don't beat keep-all on p95 | ⚠️ fails in 1 of 6 cells |
| Q1 | self-lifting cap is "safe" | ❌ |
| P2 | PLAS beats FCFS | ❌ |
| G1 (TraceLab, sealed) | `program-fcfs` latency gain generalizes (≥ 15 of 30) | ❌ 12 |
| G2 | size-aware rules win on slowdown | ✅ 17 |
| G3 | LSF/EDF don't win on latency | ✅ 0 |
| G4 | retention matters at real contexts; keep-all still best | ✅ 6.8% |
| E4 H1/H3 | Gittins + guard beats `program-fcfs` on slowdown | ❌ |
| Switch go/no-go | Kleinrock switch passes on dev | ❌ no-go |
| E5 K1 | GTS no worse than `program-fcfs` on slowdown (≤ 2 cells) | ❌ 3 cells |
| E5 K2 | GTS within 5% of FCFS on latency and slowdown | ✅ 0.935 / 0.924 |
| E5 K3 | GTS identical to `program-fcfs` on MAARA | ✅ |
| §41 A1 (dev) | slowdown penalty rises with work CV and crosses 1 | ✅ at 0.59 |
| §41 A2 (dev) | latency crosses 1 near work CV 1 (expected to fail) | ⚠️ holds weakly (0.94, not monotone) |
| §41 A3 (dev) | GTS at par with FCFS at every work CV | ✅ |
| §41 B1 (dev) | monotone latency/slowdown trade-off in Q | ❌ U-shaped |

**On the poster:** "19 pre-registered tests: 10 held, 2 held partially, 7 failed, all reported."

---

## 8. Honesty rules (non-negotiable; examiners will check)

1. **No GPU measurements exist.** The card failed (Xid 79). "RTX 5060 Ti" numbers are *simulated* from public data. Say "simulated" every time.
2. **`program-fcfs` is not our invention.** Program-level scheduling is in Parrot (OSDI 2024) and Autellix (2025). Write "an independent, pre-registered replication and characterization".
3. **Group-then-share is a known discipline:** two-level MLPS/FB (Kleinrock; Aalto, Ayesta and Righter). The only new part is choosing Q from a frozen Gittins-index prior. **Program-level Gittins is in Hermes.**
4. **Never soften E5's K1 failure, and never rescue it.** Don't drop inactive cells or switch to paired-t tests after the fact. "Misses its pre-registered test by one cell" is the wording.
5. **Label dev results.** Result 4 (§44) and fig8/fig9 are exploratory development data, not held-out claims. The "batch-aware Q" idea is future work, not a finding.
6. **"Up to 40%"** is the best overload cell. Lead with **17–36% at operating load, batch 2–4.**
7. **Q and the switch threshold are not "learned".** They are fixed constants or frozen priors.
8. **Don't call the simulator "validated on hardware".** It replays measured traces with measured or published costs, under synthetic Poisson arrivals.

---

## 9. Glossary (for small "what's this?" call-outs)

- **Program / workflow / turn:** one agent task, i.e. a chain of dependent LLM calls plus tool steps. In TraceLab, one user turn.
- **FCFS:** first-come-first-served by *request*, which is what vLLM/Ollama do by default.
- **`program-fcfs`:** serve requests of the *oldest program* first, so a program's calls stay together.
- **Group-then-share (GTS):** `program-fcfs` for a program's first Q requests, then plain FCFS.
- **p95 latency:** the 95th-percentile end-to-end task time, i.e. the tail.
- **Slowdown:** a task's time ÷ its time alone on an idle server. p95 slowdown measures fairness to short tasks.
- **Load:** arrival rate relative to capacity. Above 1.0 is overload.
- **Batch:** how many requests the GPU decodes at once.
- **Cell:** one (batch size, load) setting. **Active cell:** the scheduler actually had choices.
- **Sealed set:** held-out data locked until the policies were frozen, then run once.
- **Paired seeds / CRN:** every policy sees identical arrival sequences, so differences are the policy's.
- **Work CV:** coefficient of variation (SD ÷ mean) of task size measured as lone-replay time.
- **Ski-rental:** the online rent-or-buy rule (2-competitive) for whether to keep a finished call's KV cache.

---

## 10. Likely visitor questions (1–2 sentence answers)

- **Why simulate instead of running on a GPU?**
  - It gives controlled load and paired seeds across 40-cell maps, which takes thousands of runs.
  - The engine replays *measured* traces with measured (Mac) or published (GPU) costs.
  - Our GPU failed mid-project, so GPU numbers are simulated and labelled.
- **Why not just use vLLM?** vLLM is the FCFS baseline we compare against. We needed to swap scheduling and retention policies freely and repeat runs exactly.
- **Is `program-fcfs` new?** No. Parrot and Autellix do program-level scheduling. Our contribution is the pre-registered measurement on two workloads, and showing *when* it fails.
- **Why does grouping hurt on real traces?** Real agent turns vary hugely in size (CV 1.5 vs 0.6). Keeping a long turn's rounds together makes short turns wait behind it.
- **Why did group-then-share fail its test?** At batch 2, grouping a turn's rounds is nearly the right thing, and GTS stops grouping after 3 requests. Our dev data suggests the best grouping depth depends on batch size.
- **How big are the effects on real hardware?** Unknown: we have no GPU measurements. On simulated GPU costs the orderings hold for every batching coefficient from 0.03 to 0.841.
- **What would you do next?**
  - A batch-size-aware Q, tested on fresh held-out traces.
  - Real-GPU validation in vLLM.
  - Modelling KV reuse across a user's turns.
- **Did the agent pipeline itself work?** Yes. On 92 unseen HumanEval problems, pass@1 is 75.0% with the qwen coder vs 48.9% with llama. The paired gap is +24.0 points over 146 problems.

---

## 11. References (verify every entry before printing; these are names, not checked citations)

1. L. Kleinrock, *Queueing Systems, Vol. 2: Computer Applications* (FCFS vs processor sharing; multilevel processor sharing).
2. S. Aalto, U. Ayesta, R. Righter, work on Gittins-index optimality of MLPS disciplines (2009).
3. M. Harchol-Balter, *Performance Modeling and Design of Computer Systems* (size-based scheduling).
4. Z. Scully et al., SOAP: one clean analysis of all age-based scheduling policies.
5. M. Luo et al., Autellix (2025): program-level LLM serving, PLAS.
6. C. Lin et al., Parrot (OSDI 2024): application-aware LLM serving.
7. W. Kwon et al., vLLM / PagedAttention (SOSP 2023).
8. G.-I. Yu et al., Orca (OSDI 2022): iteration-level batching.
9. L. Zheng et al., SGLang / RadixAttention (2024).
10. M. Purohit, Z. Svitkina, R. Kumar, "Improving Online Algorithms via ML Predictions" (NeurIPS 2018): learning-augmented ski-rental.
11. TraceLab v0.0.2, uw-syfi (CC BY 4.0): public Claude Code/Codex traces.
12. M. Chen et al., HumanEval (2021).
13. Hermes: program-level Gittins scheduling for LLM workflows. Verify the exact title and authors.
14. Continuum. Verify before citing; mention it only if verified.

**Poster footer:** use 1, 2, 5, 6, 7 and 11 if space allows only six.
