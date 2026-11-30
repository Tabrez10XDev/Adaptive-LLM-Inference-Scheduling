# Project state for the conclusion deck: Adaptive LLM Inference Scheduling

**Snapshot: 2026-11-11 (FINAL).** Branch `milestone-2` at `8464e3d`. The tree is clean apart from untracked notes; nothing is running.
**Written for:** a Claude agent building the capstone conclusion deck. It assumes you know the repo: CLAUDE.md, the docs, and the provenance and sealed-set rules.
**Source of truth:** `docs/FINDINGS.md` (§N below) and `docs/DECISIONS.md` (D§N). Every number here is quoted from them, including the new FINDINGS §44.
**Do not:** run experiments, open sealed sets, set `MAARA_POLICIES_FROZEN`, or invent GPU numbers. GPU results are *simulated* from public data. The card failed (Xid 79) and the GPU work is closed.

---

## ✅ READ FIRST: everything is final, so remove any placeholders

Status as of **2026-11-11 12:45 EST**. Study A finished and is scored, and every pending item has landed. If you built slides with `⟨TBD⟩` or PRELIMINARY tags, replace them from §7 (A) and §8 (B). Nothing below is a placeholder.

| item | state |
|---|---|
| Q sweep (study B) | final: FINDINGS §44, results committed `2eb29ec` |
| Work-CV sweep (study A) | final: FINDINGS §44, results committed `8464e3d` |
| fig9_qfrontier, fig10_cv, fig11_e5_cells | final, in `plot_m3.py`, committed |
| FINDINGS §44, DECISIONS §41 scored amendment, OPEN_ISSUES §34, ROADMAP | committed `8464e3d` |

**What changed from the placeholders.** Study A came out *better than predicted*, on two counts:
- **A1 holds.** The slowdown crossover is at work CV **0.59**, and the ratio rises at every step.
- **A2, the Kleinrock latency check expected to fail, holds by its rule.** The first crossing is at work CV **0.94**. But it is **not monotone**: w150 dips back to 0.880. Say "consistent with Kleinrock, not a clean measurement".
- **A3 holds.**

Drop the old placeholder wording "latency never crosses 1".

---

## 0. One-paragraph conclusion (use as the closing slide)

For agentic LLM workloads, which are programs (chains or DAGs of LLM calls with tool steps), **program-level ordering** is the lever that matters for tail latency. It holds when task sizes are fairly even.
- On MAARA, `program-fcfs` (oldest workflow first) beat request-level FCFS, the vLLM/Ollama default, in 72 of 80 sealed cells. It was worse in none.
- The two textbook mechanisms the project set out to test, **least-slack-first scheduling and ski-rental KV retention, are negative results.**
- On real heavy-tailed agent traces (TraceLab, Claude Code and Codex), grouping still cuts latency but **multiplies p95 slowdown up to ~8.8×**.
- Three principled hybrids were tested under pre-registration:
  - program-level Gittins with a guard;
  - a Kleinrock CV switch;
  - group-then-share (GTS).
- **The best, GTS, is at least on par with FCFS on held-out data** (p95 latency 0.935, p95 slowdown 0.924). It is identical to `program-fcfs` on MAARA, but it **misses its pre-registered test against `program-fcfs` by one cell**.
- No tested rule keeps both the latency gain and FCFS's fairness under heavy tails.
- Two dev-only studies explain it:
  - The spread of task work decides grouping's fairness. `program-fcfs`'s mean-slowdown penalty starts at **work CV ≈ 0.6** and reaches 7.3× at 1.9, while GTS stays at par with FCFS across the range.
  - **The best grouping depth Q depends on batch size.**
- The durable contribution is the **evaluation method**: pre-registration, sealed sets, common random numbers and honest negative results.

---

## 1. System and method (method slides)

- **Simulator.** `simulator/engine.py` is a trace-driven continuous-batching engine with a shared KV budget. It needs stdlib, numpy and matplotlib only: no GPU and no model server. It was kept concurrent on purpose, because an earlier serial version made retention "rent" always zero.
- **Batching law.** Decode time is 1 + (n−1)·c.
  - c = 0.841 is measured on the Mac.
  - c ≈ 0.3 comes from public data for Ollama/llama.cpp (RTX 3060/3090).
  - c ≈ 0.03 is vLLM on an L4 (D§34).
- **Workload 1: MAARA.** A self-built multi-agent coding pipeline on HumanEval with local Ollama.
  - Roles: issue_parser → evaluator → RAG retriever → coder → pytest/debugger.
  - Models: qwen2.5-coder:7b; llama3.2 is used only for the evaluator and as the alternative coder.
  - Measured prefill 267.9 tok/s and decode 28.09 tok/s (§4).
  - Task-size CV 0.61, so sizes are even.
- **Workload 2: TraceLab v0.0.2.** uw-syfi/TraceLab, CC BY 4.0: real Claude Code and Codex sessions.
  - One user turn is one program: a chain of LLM rounds at qwen2.5-coder:7b rates, plus a CPU tool node after each round that called tools.
  - Context is capped at 32,768 tokens.
  - Lone-replay CV is 1.44–1.53 on the sealed sets, so sizes are heavy-tailed.
- **Cost provenance.** Every constant is labelled MEASURED / TRANSCRIBED / PUBLIC ESTIMATE / PLACEHOLDER (`CostModel.provenance()`). Profiles are `mac_ollama_measured` and `gpu_5060ti_public` (a simulated RTX 5060 Ti 16 GB, the hardware ceiling).
- **Discipline.** Show this as its own slide; it is the real contribution.
  - Hypotheses are pre-registered in DECISIONS, committed before any run, then scored as written. Amendments are recorded before runs.
  - Sealed held-out sets sit behind a freeze gate (`MAARA_POLICIES_FROZEN=<freeze commit>`). Each is used once.
  - Common random numbers: paired seeds (D§24).
  - Every run writes a manifest (git hash, dirty flag). A calibration mismatch blocks the run (D§25).
  - Oracle fields are banned for online policies (`OracleLeakError`).
  - Golden checks after engine changes (56/56 after the memoized-admission speedup).
  - Independent examiner-agent rescoring (E-4, E-8).
- **Statistics.**
  - MAARA uses paired 95% CIs over 20 seeds and counts cells as better/worse/tied.
  - From E4 on, it uses a seed-cluster bootstrap (B = 10,000, rng 39): ratio of means; the primary statistic is the **active-cell mean**; all-cell mean and median are also reported.
- **Load axes.** Name the axis on every slide.
  - **Busy axis** (MAARA sealed, §33): load 1.0 = 80% GPU busy.
  - **Capacity axis** (§36 onward, all TraceLab work): load = arrival rate / saturation throughput.
  - Each map is batch {2, 4, 8(, 16)} × 10 loads, from 0.5 to 2.0.
- **Active cell.** FCFS had a real choice in at least 5% of decisions; in inactive cells, ordering cannot matter.

---

## 2. Phase A: MAARA (done, sealed)

### Headline, §33 (sealed `final_qwen` 91 tasks and `final_llama` 92 tasks, 20 seeds, Mac c = 0.841, busy axis, freeze `f4c889b`)

Cells better / worse / tied on p95 task latency, over 80 cells:

| comparison | result |
|---|---|
| `program-fcfs` vs FCFS | **72 / 0 / 8** |
| LSF vs `program-fcfs` | 0 / 61 / 19 |
| LSF-oracle (true output lengths) vs `program-fcfs` | 0 / 63 / 17 |
| EDF vs `program-fcfs` | 0 / 59 / 21 |
| hint-priority (Dynamo-style) vs `program-fcfs` | 0 / 67 / 13 |
| SJF vs `program-fcfs` | 0 / 68 / 12 (+5% to +34% worse at batch 2–4) |

`program-fcfs` against FCFS at load 1.0, change in p95, by batch 2 / 4 / 8 / 16:
- **qwen:** −28% / −17% / −8% / −1% (n.s.). In seconds, batch 2 is −112.4 s [−145.8, −79.0].
- **llama:** −36% / −28% / −17% / −4%. In seconds, batch 2 is −267.4 s [−328.5, −206.2].
- **Largest cuts:** −38% (qwen, batch 2, load 1.50) and −40% (llama, batch 2, load 1.25).
- **Lead with 17–36% at operating load, batch 2–4.** "Up to 40%" is the best overload cell. This corrects the Milestone 2 brief.
- The gain shrinks with batch size, because a larger batch drains the queue that ordering acts on.

### Other MAARA results

| result | numbers | source |
|---|---|---|
| Autellix PLAS vs `program-fcfs` | 0 better in 80 cells, worse in 59. At load 1.0 (Mac): +91 / +67 / +23 / +1%. Also worse than FCFS (P2 failed) | §40 |
| Task-sized deadlines | LSF and EDF still 0 better of 40. Fewer misses only at batch 2, for a tail 5–22% worse | §40 |
| Retention at 1× context, sealed | Recompute is **under 1% of makespan** (keep-all 0.7%). On the fixed engine, ski-rental ties keep-all on p95 and recomputes 4.1–6.7 s more. `ski-rental-pred` is better in 1 of 6 cells (−11.2 s at headroom 0.25), so **R1 failed in 1 of 6** | §24, §35 |
| Retention at 8× context, holdout | evict-now +222 / +235 / +241 s p95 (+10–11%, significant). Ski-rental +43 / −0 / −28 s (n.s.) and +23 to +56 s more recompute | §35 |
| Retention crossover | Rent and recompute cross at ~2,000–4,000 tokens of stable context; MAARA has 480, so retention is dead there. Reusable prefix: median 4 tokens, 13.7% of prompt tokens | §7, §14a |
| Belady | Recomputes 29.4 s against LRU's 13.4 s. Eviction is bulk and block sizes differ, so Belady's optimality does not apply (seed 1) | §26 |
| Concurrency cap, sealed (S3) | Batch 4–16: 38 / 15 / 7 of 60. At batch 16 it wins 10/0/0 on both traces (−10 to −16% qwen, −20 to −33% llama). Batch-4 overload is +3 to +6% worse | §34 |
| Cap on GPU costs | Never a net gain below batch 16 | §37 |
| Self-lifting cap (`program-fcfs-qcap`) | Dominates the cap (0 worse / 25 better of 160) but **failed "safe" (Q1)**: 3 / 5 / 6 worse cells. Dev only | §39 |
| Batching-cost sensitivity | H1–H4 hold at c = 0.03, 0.15, 0.3, 0.5, 0.841, on Mac and G1 GPU rates | §36–38 |
| Task quality (pass@1), sealed | 75.0% (qwen coder) vs 48.9% (llama coder) on 92 unseen problems. Over all 146: 78.1% vs 54.1%, paired gap **+24.0 points [+15.0, +33.0]** | §28 |
| Ollama prompt cache | Rule read from the llama.cpp source (`f_keep < 0.5`). Held-out hit recall 80–81%. About 1 call in 6 hits on the holdout, 1 in 8 over all unseen traces (12.8%). An exact repeat is 335× faster | §20, §22, §28 |
| Scheduler choice | With FCFS arrival order at batch 8–16, the scheduler has a choice on only 0.3–0.4% of admissions, so most rules tie there | §27 |

---

## 3. Phase B: TraceLab public workload (done, sealed E1/E3, freeze `9297ff0`; §41, D§37)

**Sets.** 80 sealed turns (27 users, 590 rounds) and 80 dev turns (25 users, 345 rounds), split by user hash. Lone-replay CV: **sealed 1.53**, dev 2.25, against MAARA's 0.61. Sealed median 42.5 s, max 833.7 s. Batch 16 behaves exactly like batch 8, because 8,192 MB holds at most 6 requests.

**E1, sealed, 20 seeds, 30 cells.** Better / worse / tied, given as p95 latency | p95 slowdown:

| comparison | of 30 cells |
|---|---|
| `program-fcfs` vs FCFS | **12/0/18 \| 0/12/18** |
| PLAS vs `program-fcfs` | 0/12/18 \| **17/0/13** |
| LSF vs `program-fcfs` | 0/4/26 \| 18/0/12 |
| EDF vs `program-fcfs` | 0/7/23 \| 18/0/12 |

- **G1 fails.** It needed 15 latency wins and got 12. **G2 holds:** PLAS beats `program-fcfs` on slowdown in 17 cells, against 3 needed. **G3 holds:** LSF and EDF have 0 latency wins.
- **`program-fcfs` against FCFS, p95 latency:** −12% to −72% in overload, from load 0.9 at batch 2 and from 1.25 at batches 4 and 8. At batch 2: −15, −29, −39, −59, −71, −72% at loads 0.9 to 2.0.
- **`program-fcfs` against FCFS, p95 slowdown:**
  - at batch 4, +163% to +638% from load 1.0;
  - at batch 8, +192% to +779%;
  - so it **multiplies p95 slowdown up to 8.8×**.
- PLAS, LSF and EDF undo it: from load 1.0, against `program-fcfs` they reach −54% to −92%, −49% to −83% and −59% to −86% on slowdown.
- **E1 bootstrap, computed after the fact:** `program-fcfs`/FCFS p95 latency 0.768 [0.733, 0.806] active (0.874 all-cell), p95 slowdown **4.11 [3.78, 4.40]** active.

**Mechanism.** Slowdown by size fifth, dev data, load 1.5 (figure 8):
- On TraceLab, `program-fcfs` hurts every fifth but the largest. The smallest fifth gets 7.28, against FCFS's 3.37.
- On MAARA every rule trades one size class for another, and with even sizes the trade nets in `program-fcfs`'s favour.
- **The reason:** short turns wait behind a long turn whose rounds are kept together.

**E3, sealed retention (G4 holds).**
- Under keep-all at util 0.8, recompute is **6.8% of makespan** (585.6 s of 8,581 s). On MAARA it is under 1%.
- Every early-release policy is significantly worse than keep-all on recompute in 8 of 8 cells, and on p95 in 7 of 8:
  - ski-rental: +4.9 to +23.0 s;
  - evict-now: +902 to +2,050 s.
- **Retention starts to matter at real context sizes, but keep-all still wins.**

---

## 4. Phase C: the hybrid ("fix") attempts, which is the current story

Make this a timeline slide, E4 → switch → GTS.

### E4: program-level Gittins with a tail guard (sealed2, freeze `0b2622d`; §42, D§38): FAILED
- **Set:** sealed2, 40 turns, 856 rounds. It was heavy: 21.4 rounds per turn, against 8.0 for the split. Only **4 of 30 cells were active**.
- **H1 fails:** slowdown wins against `program-fcfs` 3 / worse 0, against ≥15 needed. Active mean 0.964 [0.889, 1.025].
- **H2 holds weakly.** **H3 fails:** against `plas-guard-x2`, 0 better and 2 worse.
- **Why:**
  - The guard promoted any task older than 2 × 145.2 s = 290 s.
  - In overload every task is past that, so the rule became `program-fcfs`.
  - At load 2.0 with batch 4/8, p95 slowdown was ~71 against FCFS's ~9.9, about 7×.
  - Any absolute age limit collapses this way.
- **Prior art:** program-level Gittins is **Hermes**. It is not new.

### The Kleinrock switch (D§39): dev NO-GO, then exploratory in E5
- **Rule:** start as `program-fcfs`; switch to FCFS when the online Kaplan–Meier CV of requests per task reaches 1.1. This is Kleinrock's FCFS-vs-PS result at C² = 1.
- **On dev:** it passed on representative data and never switched on MAARA in 800 runs. It failed on the 40-turn stress set, because its 30-task warm-up covered 75% of the run.
- **In E5, exploratory:** it switched in all 600 runs at the 30th arrival. It passes K2 (latency 0.962, slowdown 0.979) and fails K1 (0.619, 4 cells beyond).

### E5: group-then-share, GTS (sealed3, freeze `2f7026a`; §43, D§39–40): headline fails by one cell
- **Rule:** a turn keeps oldest-program priority for its first **Q** requests, then joins request-level FCFS. Q = the first k with Gittins index(k) < index(0) under the frozen dev prior, which gives **Q = 3 on TraceLab and Q = ∞ on MAARA**. On MAARA, GTS *is* `program-fcfs`.
- **Set:** sealed3, 160 turns, 1,279 rounds, 18 users, stratified by requests per turn (R ≤ 116), lone-replay CV 1.44.
  - 20 seeds; batches 2/4/8 × 10 loads; **18 of 30 cells active**.
  - The run took 99,692 s (27.7 h).

| test | statistic (active-cell mean, bootstrap 95%) | cells beyond | verdict |
|---|---|---|---|
| K1 vs `program-fcfs`, p95 slowdown (hi < 1.00, ≤ 2 beyond 0) | 0.555 [0.508, 0.629] | **3** | **FAILS** |
| K2 vs FCFS, p95 latency (hi ≤ 1.05, ≤ 2 beyond 0.05) | **0.935 [0.920, 0.952]** | 0 | holds |
| K2 vs FCFS, p95 slowdown | **0.924 [0.905, 0.946]** | 1 | holds |
| K3 identical to `program-fcfs` on MAARA (every seed and cell) | identical | — | holds |
| K4 vs `program-fcfs`, p95 latency (reported only) | 1.874 [1.700, 2.059] | — | — |

- **Headline (K1 ∧ K2 ∧ K3): DOES NOT HOLD.** No verdict is fragile. All-cell means: K1 0.594, K2 0.955 / 0.943, K4 1.532.
- **The three K1 cells are all at batch 2:**
  - load 0.60 (inactive, lo 1.013);
  - load 0.70 (lo 1.011);
  - load 1.50 (1.342 [1.088, 1.710]).
- **E-8 independent rescore:**
  - Its own code reproduced every number to the third decimal.
  - K1 fails in 200 of 200 other bootstrap seeds.
  - The only readings under which K1 passes (dropping inactive cells, per-cell paired t) are post-hoc. **Do not use them to rescue the result.**

Selected cells, p95 slowdown | p95 latency (s), mean of 20 seeds:

| cell | fcfs | `program-fcfs` | gts |
|---|---|---|---|
| b2 1.50 | 46.3 \| 7,422 | **28.3 \| 1,170** | 38.0 \| 6,172 |
| b2 2.00 | 85.7 \| 12,463 | 104.7 \| 1,954 | **74.3** \| 11,084 |
| b4 2.00 | **72.7** \| 11,111 | 531.8 \| 8,119 | 74.2 \| 10,948 |
| b8 2.00 | **78.0** \| 11,012 | 576.9 \| 9,262 | 86.3 \| 11,277 |

**How to read E5.**
- GTS removes `program-fcfs`'s 7× slowdown blow-up at batch 4/8: against `program-fcfs` the ratio is 0.14–0.27.
- It loses at batch 2, where grouping is nearly right. There `program-fcfs` cuts p95 latency 6× at load 1.5.
- It keeps little of the latency gain: 1.87× `program-fcfs`'s p95 latency.
- **Disclosure:** sealed3 shares 16 of its 18 users with E1 and E4, so this is the third test on the same user pool. GTS was also chosen on dev data after the switch's no-go.

---

## 5. Cross-workload picture: why the size distribution decides the rule

`program-fcfs`/FCFS, active-cell mean ratios (dev and sealed maps already on disk):

| workload (CV of requests per turn) | mean latency | mean slowdown | p95 latency | p95 slowdown |
|---|---|---|---|---|
| MAARA holdout (≈0.4–0.6) | 0.889 | 0.977 | 0.834 | 1.214 |
| TraceLab dev3 (1.62) | 0.934 | 1.716 | 0.705 | 2.302 |
| TraceLab sealed3 (1.66) | 0.961 | 2.196 | 0.652 | 3.530 |

- As the size spread rises, grouping's slowdown cost explodes: p95 slowdown goes 1.21 → 2.30 → 3.53.
- Its latency gain persists, and even grows on p95.
- **Kleinrock's crossover at C² = 1 is about mean response time.** Here grouping still wins on mean latency at CV 1.6, because batching makes the system multi-server and tool phases add think time.
- **This is the motivation for D§41 (§7–8 below).**

---

## 6. Pre-registered hypothesis scorecard (appendix slide)

| D§ | hypothesis | verdict |
|---|---|---|
| §31 | S1 `program-fcfs` never worse than FCFS, better broadly (sealed) | **holds** (72/0/8) |
| §31 | S2 LSF not better than `program-fcfs` | **holds** (0/61/19) |
| §31 | R1 retention (ski-rental-pred not better on p95) | held before the fix; **fails 1 of 6** on the fixed engine |
| §31/§34 | S3 concurrency cap | mixed: helps at batch 16, costs 3–6% at batch-4 overload |
| §33/34 | H1–H4 (conclusions robust across the batching coefficient) | **hold** in every pass |
| §35 | Q1 qcap "safe" / Q2 / Q3 | Q1 **fails**, Q2 holds, Q3 holds in 2 of 3 |
| §36 | P1 / P2 (PLAS) / T1 / T2 (task deadlines) | P1 holds, P2 **fails**, T1 and T2 hold |
| §37 | G1 `program-fcfs` generalizes to TraceLab (latency) | **fails** (12 of 15 needed) |
| §37 | G2 size-aware rules win on slowdown | **holds** (17) |
| §37 | G3 LSF and EDF do not win latency | **holds** (0) |
| §37 | G4 retention matters at real contexts, keep-all best | **holds** (6.8%) |
| §38 | E4 H1 / H2 / H3 (Gittins with guard) | **fails** / holds weakly / **fails** |
| §39 | kleinrock-switch go/no-go on dev | **NO-GO** |
| §39–40 | E5 K1 / K2 / K3 (GTS) | **fails by 1 cell** / holds / holds |
| §41 | B1 Q sweep monotone frontier (dev) | **fails** (§8) |
| §41 | A1 slowdown crossover vs work CV (dev) | **holds** (crossover at work CV 0.59) |
| §41 | A2 latency crosses 1 at work CV ≈ 1 (Kleinrock; expected to fail) | **holds by its rule, weakly** (first crossing 0.94; w150 back below 1) |
| §41 | A3 GTS at par with FCFS at every work CV (dev) | **holds** (0.917–1.001) |

---

## 7. D§41 "When does grouping win?" (exploratory, dev data only, no sealed claim)

Pre-registered in `d7925e7` and `23d424c`. Two studies; the sealed sets are spent.

- **A, work-CV sweep: DONE, scored (FINDINGS §44).** fig10_cv.
  - The first sets (`tracelab_cv050`–`cv160`) controlled the CV of *requests per turn*, but their CV of *work* was 1.22–3.73, never below 1. So they could not test the theory, and they were not run.
  - The owner chose to retarget on work: five dev sets with mean work fixed at about 190 s per turn.
  - Batch 4, 10 capacity loads, 5 seeds, policies fcfs, `program-fcfs` and `gts`.
  - Ratios are active-cell means with bootstrap 95% intervals:

    | set | work CV | CV of R | active cells | `program-fcfs`/FCFS mean slowdown | mean latency | p95 latency (point) | `gts`/FCFS p95 slowdown |
    |---|---|---|---|---|---|---|---|
    | w050 | 0.50 | 0.92 | 5 | 0.843 [0.770, 0.920] | 0.750 [0.701, 0.831] | 0.632 | 0.984 [0.954, 1.010] |
    | w075 | 0.74 | 0.90 | 4 | 1.264 [1.111, 1.400] | 0.829 [0.784, 0.885] | 0.632 | 0.930 [0.906, 0.946] |
    | w100 | 0.99 | 1.13 | 5 | 2.930 [1.910, 3.494] | 1.043 [1.012, 1.071] | 0.814 | 0.953 [0.925, 0.989] |
    | w150 | 1.46 | 1.59 | 5 | 3.038 [2.605, 3.235] | 0.880 [0.847, 0.962] | 0.621 | 0.917 [0.886, 0.961] |
    | w200 | 1.91 | 1.82 | 2 | 7.297 [5.098, 8.381] | 1.533 [1.291, 1.709] | 0.772 | 1.001 [0.957, 1.034] |

  - **Verdicts:**
    - **A1 holds.** The slowdown ratio rises at every step and crosses 1 at **work CV 0.59**.
    - **A2 holds by its rule but weakly.** The first latency crossing is at **work CV 0.94**, as Kleinrock's FCFS-vs-PS result predicts for mean response time. The ratio is not monotone, though: w150 is 0.880, and w200 rests on 2 active cells. Present it as *consistent with* the theory.
    - **A3 holds.** GTS is at par with FCFS at every level.
  - **The slide story:** "The spread of task work decides whether grouping is fair: the slowdown penalty switches on at work CV ≈ 0.6. Grouping's p95-latency gain survives at every level (0.62–0.81). One knob, GTS, stays at par with FCFS across the whole range."
  - **Limits:**
    - dev data from one source;
    - batch 4 only, 5 seeds;
    - 2–5 active cells of 10;
    - the CV of R moves with the CV of work;
    - simulated costs.
- **B, Q trade-off: RUN, scored here (§8).**

---

## 8. The GTS Q sweep (dev3, D§41 B). FINDINGS §44

- **Run:**
  - dev3 (160 dev turns, 1,456 rounds); batches 2/4/8 × 10 capacity loads; 5 seeds; `gpu_5060ti_public`.
  - Policies `gts-q1/q2/q5/q8` plus fcfs and `program-fcfs`.
  - At `23d424c` with a clean tree; 24,484 s.
  - Output `results/tracelab/F1_qsweep_dev3.{json,log}`, committed at `2eb29ec`.
- **Q = 3** is D5_dev3's `gts`. The paired-seed (CRN) check passed: fcfs and `program-fcfs` are identical seed for seed.
- **Q = 0** is FCFS and **Q = ∞** is `program-fcfs`.
- Scored with `experiments.when_grouping --qsweep`.

Ratio to FCFS, active-cell mean [bootstrap 95%], given as **p95 latency | p95 slowdown**:

| Q | all batches | batch 2 | batch 4 | batch 8 |
|---|---|---|---|---|
| 0 (FCFS) | 1.000 \| 1.000 | 1.000 \| 1.000 | 1.000 \| 1.000 | 1.000 \| 1.000 |
| 1 | 1.001 \| 0.996 | 0.999 \| 0.995 | 1.004 \| 0.991 | 1.002 \| 1.001 |
| 2 | 0.961 \| 0.848 | 0.930 \| 0.778 | 0.994 \| 0.949 | 1.013 \| 0.935 |
| **3 (Gittins prior)** | **0.921 \| 0.776** | 0.871 \| 0.706 | **0.985 \| 0.892** | **0.990 \| 0.848** |
| 5 | 0.913 \| 0.783 | 0.802 \| 0.627 | 1.081 \| 1.039 | 1.041 \| 0.942 |
| 8 | 0.877 \| 0.824 | **0.732 \| 0.546** | 1.087 \| 1.214 | 1.052 \| 1.173 |
| ∞ (`program-fcfs`) | 0.705 \| 2.302 | 0.590 \| 1.048 | 0.843 \| 4.075 | 0.871 \| 3.870 |

Selected intervals (all batches):
- Q = 3: latency 0.921 [0.907, 0.952], slowdown 0.776 [0.756, 0.857].
- Q = 8: latency 0.877 [0.824, 1.013], slowdown 0.824 [0.776, 1.004].
- Q = ∞: latency 0.705 [0.664, 0.778], slowdown 2.302 [1.947, 2.489].

At batch 2:
- Q = 8: latency 0.732 [0.700, 0.817], slowdown 0.546 [0.491, 0.742].
- Q = 3: latency 0.871 [0.851, 0.918], slowdown 0.706 [0.673, 0.819].

**Verdicts.**
- **B1 FAILS.** The prediction was that latency falls and slowdown rises monotonically as Q grows, with at most 1 inversion each. Latency had 1 inversion and slowdown had **3**.
  - Slowdown is **U-shaped**, not monotone. It falls from Q = 0 to a minimum near Q = 3, then rises; at Q = ∞ it jumps to 2.3×.
- **B2 (reported, post-hoc, dev only).** At batch 2, **Q = 5 and Q = 8 both beat Q = 3 on both metrics.**

**What it says (dev only; frame as an observation, not a claim).**
1. **Every finite Q from 2 to 8 is below FCFS on both p95 metrics overall, by point estimate.**
   - The intervals are clearly below 1 only for Q = 2 and Q = 3. For Q = 5 and Q = 8, the latency upper bounds are 1.030 and 1.013, and Q = 8's slowdown bound is 1.004.
   - So a little grouping looks like a free lunch against FCFS. Full grouping (Q = ∞) is not: it buys latency (0.705) at a 2.3× slowdown cost.
2. **The best Q depends on batch size.**
   - At batch 2, more grouping keeps helping up to Q = 8: latency 0.732, slowdown 0.546, both better than FCFS and better than Q = 3.
   - At batches 4 and 8, Q = 3 is the sweet spot, and Q ≥ 5 is worse than FCFS on slowdown at batch 4 (1.039, 1.214).
   - The prior-derived Q = 3 is right at batch 4/8 and too small at batch 2.
3. **This explains, after the fact, why E5's K1 failed only at batch 2.** GTS with Q = 3 ungroups too early when there are only 2 slots.
   - This points to a **batch-aware Q** as future work. Do not claim it: it was found on dev data after seeing the sealed result.
   - Prior-art flag: tuning the MLPS threshold to the system is standard (Aalto, Ayesta and Righter; Scully's SOAP). Only the LLM-agent measurement would be new.

**fig9 is final:** `results/figures/m3/fig9_qfrontier.{png,pdf}`. It plots p95 latency against p95 slowdown as ratios to FCFS, with Q-labelled points and one panel each for all batches, b2, b4 and b8.

---

## 9. Novelty and prior art (be blunt; verify every citation before use)

| idea in this project | status | closest prior work |
|---|---|---|
| Program-level ordering (`program-fcfs`) | **not new** | Parrot (Lin et al., OSDI 2024), Autellix (Luo et al., 2025), Continuum |
| Program-level Gittins (E4) | **not new**, and it failed | Hermes |
| GTS (group first Q, then FCFS) | **two-level MLPS/FB**, not new as a discipline | Kleinrock vol. 2; Aalto, Ayesta and Righter (2009); Scully's SOAP; Autellix PLAS is the closest LLM version. The only new part is Q from a frozen Gittins prior |
| Kleinrock CV switch | based on the FCFS-vs-PS result at C² = 1 | Kleinrock |
| Ski-rental retention | negative result | Purohit, Svitkina and Kumar (NeurIPS 2018) |
| Continuous batching, KV paging, prefix cache | background | Orca (OSDI 2022), vLLM/PagedAttention (SOSP 2023), SGLang/RadixAttention (2024) |

**Defensible contribution:**
1. An independent, pre-registered replication and measurement of program-level scheduling on two workloads, one self-built and one public real-agent.
2. Showing that heavy-tailed task sizes flip the ranking on slowdown, with the mechanism.
3. Three pre-registered hybrid attempts with honest negative or partial results.
4. The evaluation method itself.

---

## 10. Threats to validity and limitations (one slide, 3–5 bullets)

- **Simulator, not hardware.**
  - Costs are Mac-measured or simulated GPU from public data.
  - The batching law 1 + (n−1)c is assumed.
  - There are no real-GPU measurements; the card failed.
  - CPU stages are Mac-timed.
- **Workloads.**
  - MAARA is self-built (HumanEval, one model family).
  - TraceLab is one public source at one model's rates.
  - Turns are capped at 116 rounds in E5, context at 32,768 tokens.
  - KV reuse across a human's turns is not modelled (OPEN_ISSUES §33).
- **Arrivals are synthetic.** Arrivals use Poisson re-timing, and seeds vary arrival times, not tasks.
- **Data reuse.**
  - The TraceLab user pool was reused across E1, E4 and E5: three tests.
  - Designs were informed by earlier sealed results: E1 informed §38, and sealed2 informed §40.
- **Statistics.**
  - p95 is taken over a finite set of turns (40 turns ≈ the 2nd-worst task).
  - Many cells are inactive.
  - Cells are correlated and there is no multiple-comparison correction, so cell counts show consistency, not independent tests.
- **Engine fixes.** A KV-accounting leak was fixed late (2026-10-24). It changed retention numbers, not scheduling verdicts, and both versions are reported. The admission-pricing speedup was golden-checked.
- **The model chooser** serves one model per iteration, which no policy controls (OPEN_ISSUES §28).

---

## 11. Figures available

Under `results/figures/m3/` (PNG and PDF; `README.md` in that folder lists sources). `make figures-m3` regenerates them offline from the results JSONs.

| fig | content | deck use |
|---|---|---|
| fig1_headline | `program-fcfs` vs FCFS p95 change against load, per batch, sealed qwen and llama (§33) | Phase A headline |
| fig2_league | better/worse/tied against `program-fcfs` for every rule, including SJF and PLAS | "nothing beats it" |
| fig3_sensitivity | headline vs batching coefficient, Mac and GPU rates (§36–38) | robustness |
| fig4_retention | recompute and p95 at 1× vs 8× (§24, §35) | retention negative result |
| fig5_cap | cap / qcap heatmap, batch × load, Mac vs GPU | backup slide |
| fig6_plas | why PLAS loses: size distribution (CV 0.61) next to the p95 gap (§40) | backup |
| fig7_tracelab | TraceLab vs MAARA: latency, slowdown, rule counts, size distributions (E1) | Phase B headline |
| fig8_size | slowdown by size fifth, MAARA vs TraceLab dev (§41) | mechanism |
| fig9_qfrontier | Q frontier, from §8 | Q-sweep slide |
| fig10_cv | `program-fcfs`/FCFS mean slowdown and mean latency against the CV of task work (log y), w sets (§7) | "when does grouping win" slide |
| fig11_e5_cells | E5 per cell: GTS vs FCFS (latency, slowdown) and vs `program-fcfs` (slowdown), by batch × load; orange marks the failing cells | E5 slide |

Draw the "fix attempts" timeline (E4 → switch → GTS) natively in the slides.

---

## 12. Suggested deck arc (about 12–15 slides)

1. **Title.** Then the one-line claim: "For agent workloads, schedule the program, but how much depends on the size distribution."
2. **The problem.** Agent workloads are programs, and servers schedule requests (the vLLM/Ollama FCFS default).
3. **The two textbook mechanisms tested,** ski-rental retention and LSF, and the two workloads (MAARA, TraceLab).
4. **Method and discipline:** the simulator, cost provenance, pre-registration, sealed sets, CRN.
5. **Phase A result:** `program-fcfs` 72/0/8, −17% to −36% (fig1).
6. **Negative results:** LSF, SJF, PLAS, EDF all lose (fig2); retention under 1% at 1×, keep-all wins (fig4).
7. **Robustness:** c = 0.03 to 0.841 (fig3).
8. **Phase B:** real agent traces flip slowdown, 4.11× p95 slowdown (fig7); the mechanism by size fifth (fig8).
9. **Retention at real contexts:** 6.8% of makespan, keep-all still wins.
10. **Phase C timeline:** E4 fails, the switch is a NO-GO, GTS.
11. **E5:** GTS at par with FCFS (0.935 and 0.924), identical on MAARA, K1 fails by 1 cell. Show it honestly.
12. **When does grouping win? (dev):** the slowdown penalty switches on at work CV ≈ 0.6, and GTS stays at par throughout (fig10). The Q frontier: a little grouping beats FCFS on both metrics, and the best Q depends on batch size (fig9).
13. **Scorecard:** every pre-registered test with its verdict.
14. **Contributions vs prior art** (§9), and **limitations** (§10).
15. **Future work:**
    - a batch-aware Q, tested on fresh held-out traces;
    - separating the CV of R from the CV of work, and more batches and seeds for the work-CV sweep;
    - real-GPU validation;
    - inter-turn KV reuse.

---

## 13. Repository housekeeping (not deck content)

- **All of D§41 is closed** (2026-11-11, `8464e3d`, pushed): results, FINDINGS §44, figures 9–11, docs. The a-work worktree and branch are removed.
- Nothing is running. No experiments remain.
