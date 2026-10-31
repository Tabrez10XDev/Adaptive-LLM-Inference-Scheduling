"""
Score DECISIONS 41 (exploratory, development data only): when does grouping
a program's rounds win?

    A  CV sweep. Maps on tracelab_w050 ... w200 (batch 4; the amendment's
       sets at a fixed CV of work) or tracelab_cv050 ... cv160 (CV of rounds
       per turn): the program-fcfs/FCFS ratio on mean slowdown (A1) and mean
       latency (A2) against the set's achieved CV, and gts/FCFS p95 slowdown
       at every level (A3).
    B  Q trade-off on dev3. gts with Q = 1, 2, 5, 8 from the Q-sweep map, Q = 3
       from D5_dev3 (after a common-random-numbers check), Q = 0 = fcfs and
       Q = infinity = program-fcfs: the ratio to FCFS on p95 latency and p95
       slowdown (B1), and Q = 3's place at batch 2 (B2).

Ratios are the seed-cluster bootstrap active-cell mean (all-cell mean where a
map has no active cell), as `experiments.score_sealed.score`.

    ./venv/bin/python -m experiments.when_grouping \\
        --qsweep results/tracelab/F1_qsweep_dev3.json \\
        --cv results/tracelab/F2_cv050.json ... --out results/tracelab/F_when_grouping.json
    ./venv/bin/python -m experiments.when_grouping --lone     # lone-replay CV of each cv set
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import os
import statistics as st

from experiments.score_sealed import map_cells, score

LAT, SLOW = "p95_task_latency_s", "p95_slowdown"
MLAT, MSLOW = "mean_task_latency_s", "mean_slowdown"
PER_SEED_KEYS = ("p50_task_latency_s", "p95_task_latency_s", "mean_task_latency_s",
                 "deadline_miss_rate", "p95_slowdown", "mean_slowdown")
Q_POLICIES = [(0, "fcfs"), (1, "gts-q1"), (2, "gts-q2"), (3, "gts-q3"), (5, "gts-q5"),
              (8, "gts-q8"), (math.inf, "program-fcfs")]
D5_DEV3 = "results/tracelab/D5_dev3.json"


def ratio(d, policy, base, key):
    """{value, lo, hi, basis}: active-cell mean, or all-cell mean if none is active."""
    b = score(d, policy, base, key)["bootstrap"]
    if b["n_active"]:
        return dict(b["active_mean"], basis="active", n=b["n_active"])
    return dict(b["mean"], basis="all", n=b["n_cells"])


def only_batch(d, mb):
    return dict(d, batches=[b for b in d["batches"] if b["max_batch"] == mb])


def inversions(xs, rising):
    return sum((b < a) if rising else (b > a) for a, b in zip(xs, xs[1:]))


def crossing(xs, ys):
    """First x where y crosses 1, by linear interpolation, or None."""
    for (x0, y0), (x1, y1) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if (y0 - 1) * (y1 - 1) <= 0 and y0 != y1:
            return x0 + (1 - y0) * (x1 - x0) / (y1 - y0)
    return None


def crn_identical(a, b, policies=("fcfs", "program-fcfs")):
    ca, cb = map_cells(a), map_cells(b)
    return len(ca) == len(cb) and all(
        x["policies"][p]["per_seed"][k] == y["policies"][p]["per_seed"][k]
        for x, y in zip(ca, cb) for p in policies for k in PER_SEED_KEYS)


def with_q3(qmap, d5):
    """The Q-sweep map with D5_dev3's gts as gts-q3, if the shared baselines agree."""
    if "gts-q3" in map_cells(qmap)[0]["policies"]:
        return qmap, "run"
    if not crn_identical(qmap, d5):
        raise SystemExit("fcfs/program-fcfs differ from D5_dev3: run gts-q3 (DECISIONS 41)")
    out = copy.deepcopy(qmap)
    for b, b5 in zip(out["batches"], d5["batches"]):
        for c, c5 in zip(b["cells"], b5["cells"]):
            c["policies"]["gts-q3"] = c5["policies"]["gts"]
    return out, "D5_dev3 gts"


def part_b(qmap, d5):
    d, q3_from = with_q3(qmap, d5)
    rows = {"all": [], "q3_from": q3_from}
    batches = [b["max_batch"] for b in d["batches"]]
    for scope, dd in [("all", d)] + [(f"b{mb}", only_batch(d, mb)) for mb in batches]:
        pts = []
        for q, pol in Q_POLICIES:
            if pol == "fcfs":
                lat = slow = {"value": 1.0, "lo": 1.0, "hi": 1.0, "basis": "-", "n": 0}
            else:
                lat, slow = ratio(dd, pol, "fcfs", LAT), ratio(dd, pol, "fcfs", SLOW)
            pts.append({"q": q, "policy": pol, "lat": lat, "slow": slow})
        rows[scope] = pts
    pts = rows["all"]
    lat_inv = inversions([p["lat"]["value"] for p in pts], rising=False)
    slow_inv = inversions([p["slow"]["value"] for p in pts], rising=True)
    b2 = rows.get("b2", [])
    q3 = next((p for p in b2 if p["q"] == 3), None)
    dominating = [p["q"] for p in b2 if q3 and p["q"] != 3
                  and p["lat"]["value"] < q3["lat"]["value"]
                  and p["slow"]["value"] < q3["slow"]["value"]]
    return {"points": rows, "lat_inversions": lat_inv, "slow_inversions": slow_inv,
            "B1": "HOLDS" if lat_inv <= 1 and slow_inv <= 1 else "FAILS",
            "B2_dominating_q3_at_b2": dominating}


def achieved_cv(trace_set):
    """(CV of R, mean R, CV of work or None) from the set's header."""
    from simulator.adapters.tracelab import DATA_DIR, SOURCES, read_derived
    hdr, _ = read_derived(os.path.join(DATA_DIR, SOURCES[trace_set]))
    c = hdr["counts"]
    return c["rounds_per_turn_cv"], c["rounds_per_turn_mean"], c.get("work_cv")


# A2's window: the levels the crossing must fall between, per family of sets.
A2_WINDOW = {"tracelab_cv": ("tracelab_cv075", "tracelab_cv125"),
             "tracelab_w": ("tracelab_w075", "tracelab_w150")}


def part_a(maps):
    levels = []
    for d in maps:
        ts = d["manifest"]["params"]["trace_set"]
        cv_r, mean_r, cv_w = achieved_cv(ts)
        # The x axis is the CV the family controls: work for the w sets.
        levels.append({"trace_set": ts, "cv": cv_w if cv_w is not None else cv_r,
                       "cv_r": cv_r, "cv_work": cv_w, "mean_r": mean_r,
                       "slow": ratio(d, "program-fcfs", "fcfs", MSLOW),
                       "lat": ratio(d, "program-fcfs", "fcfs", MLAT),
                       "gts_p95_slow": ratio(d, "gts", "fcfs", SLOW),
                       "gts_p95_lat": ratio(d, "gts", "fcfs", LAT)})
    levels.sort(key=lambda r: r["cv"])
    cvs = [r["cv"] for r in levels]
    s = [r["slow"]["value"] for r in levels]
    m = [r["lat"]["value"] for r in levels]
    x_s, x_m = crossing(cvs, s), crossing(cvs, m)
    by = {r["trace_set"]: r["cv"] for r in levels}
    fam = next(f for f in A2_WINDOW if levels[0]["trace_set"].startswith(f)
               and levels[0]["trace_set"][len(f):].isdigit())
    lo, hi = (by.get(n) for n in A2_WINDOW[fam])
    a1 = inversions(s, rising=True) <= 1 and s[0] < 1 < s[-1]
    a2 = x_m is not None and lo is not None and hi is not None and lo <= x_m <= hi
    a3 = all(r["gts_p95_slow"]["value"] <= 1.05 for r in levels)
    return {"levels": levels, "slow_crossing_cv": x_s, "lat_crossing_cv": x_m,
            "A1": "HOLDS" if a1 else "FAILS", "A2": "HOLDS" if a2 else "FAILS",
            "A3": "HOLDS" if a3 else "FAILS"}


def lone_replay_cv(trace_set):
    """CV of each task's lone-replay time: batch 4, c = 0.3, 8,192 MB, seed-1 order."""
    from experiments.common import build, make_estimator
    from simulator.engine import Engine, EngineConfig
    from simulator.policies import RETENTIONS, SCHEDULERS
    from simulator.workload import CostModel, CpuStageSeconds, StageTokens
    cost = CostModel.from_profile("gpu_5060ti_public")
    tok, cpu = StageTokens.from_measured(), CpuStageSeconds.from_measured()
    tasks = build(1, 1, 0.01, cost, tok, cpu, trace_set=trace_set)
    eng = Engine(tasks, cost, EngineConfig(kv_budget_mb=8192, max_batch=4),
                 retention=RETENTIONS["lru"](), scheduler=SCHEDULERS["fcfs"](),
                 estimator=make_estimator(trace_set, cost, tok, cpu))
    iso = [eng._isolated_service_s(t) for t in tasks]
    m, sd = st.fmean(iso), st.pstdev(iso)
    return {"n": len(iso), "mean_s": m, "sd_s": sd, "median_s": st.median(iso),
            "max_s": max(iso), "cv": sd / m}


def _f(r):
    return f"{r['value']:.3f} [{r['lo']:.3f}, {r['hi']:.3f}] ({r['basis']})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qsweep")
    ap.add_argument("--d5", default=D5_DEV3)
    ap.add_argument("--cv", nargs="*", default=[])
    ap.add_argument("--lone", action="store_true", help="print each cv set's lone-replay CV")
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.lone:
        from simulator.adapters.tracelab import CV_SETS, W_SETS
        for ts in [*CV_SETS, *W_SETS]:
            if not os.path.exists(os.path.join("data", "external", "tracelab",
                                               {**CV_SETS, **W_SETS}[ts])):
                continue
            cv, mean_r, _ = achieved_cv(ts)
            lr = lone_replay_cv(ts)
            print(f"{ts}: R mean {mean_r:.2f} CV {cv:.2f}; lone-replay n={lr['n']} mean "
                  f"{lr['mean_s']:.1f} s SD {lr['sd_s']:.1f} median {lr['median_s']:.1f} "
                  f"max {lr['max_s']:.1f} CV {lr['cv']:.2f}")
        return 0
    out = {}
    if args.qsweep:
        with open(args.qsweep) as fh, open(args.d5) as f5:
            b = part_b(json.load(fh), json.load(f5))
        out["B"] = b
        print(f"B: Q = 3 from {b['points']['q3_from']}")
        for scope, pts in b["points"].items():
            if scope == "q3_from":
                continue
            print(f"  {scope}")
            for p in pts:
                print(f"    Q {p['q']!s:>4}  p95 latency {_f(p['lat'])}  p95 slowdown {_f(p['slow'])}")
        print(f"B1 {b['B1']} (inversions: latency {b['lat_inversions']}, "
              f"slowdown {b['slow_inversions']})")
        print(f"B2 Q values better than Q = 3 on both at batch 2 (dev-only, post-hoc): "
              f"{b['B2_dominating_q3_at_b2'] or 'none'}")
    if args.cv:
        maps = []
        for p in args.cv:
            with open(p) as fh:
                maps.append(json.load(fh))
        a = part_a(maps)
        out["A"] = a
        for r in a["levels"]:
            print(f"  {r['trace_set']:16s} CV {r['cv']:.2f} (of R {r['cv_r']:.2f}) R {r['mean_r']:.2f}  "
                  f"pf/fcfs mean slowdown {_f(r['slow'])}  mean latency {_f(r['lat'])}  "
                  f"gts/fcfs p95 slowdown {_f(r['gts_p95_slow'])}")
        print(f"A1 {a['A1']} (slowdown crossing at CV {a['slow_crossing_cv']})")
        print(f"A2 {a['A2']} (latency crossing at CV {a['lat_crossing_cv']})")
        print(f"A3 {a['A3']}")
    if args.out:
        with open(args.out, "w") as fh:
            json.dump(out, fh, indent=1, default=str)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
