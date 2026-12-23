"""Recompute the paper's headline numbers from the raw per-case logs and compare.

Independent of the ``emit_*`` scripts: every value is counted here directly from the JSONL
rows, so an error in a table script does not hide itself. No model calls; a few seconds.

  python -m specmirror.harness.verify_claims                # every claim
  python -m specmirror.harness.verify_claims --only C01     # one claim (for a demo)
  python -m specmirror.harness.verify_claims --hashes       # also check Evidence/SHA256SUMS

``--data`` points at the directory holding ``runs/`` and ``labels/`` (default ``data``).
Exit code 1 if a recomputed value differs from the paper at the paper's rounding.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from collections.abc import Callable, Iterable
from pathlib import Path

from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[3]
SUMS = ROOT / "Evidence" / "SHA256SUMS"
FLAG = ("violation", "anomaly")
JUDGES = ("b1", "b2", "b5", "b6")
Values = dict[str, float]


class Data:
    def __init__(self, root: Path):
        self.root = root

    def rows(self, name: str) -> list[dict]:
        text = (self.root / f"{name}.jsonl").read_text(encoding="utf-8")
        return [json.loads(x) for x in text.splitlines() if x.strip()]


def mean(xs: Iterable[float]) -> float:
    xs = list(xs)
    return sum(xs) / len(xs)


def units(rows: list[dict]) -> dict[str, dict[str, tuple[bool, list[int]]]]:
    """{method: {unit: (is_bug, [flag per clause])}}; a unit is a bug if a clause is violated."""
    out: dict = defaultdict(dict)
    for r in rows:
        bug, flags = out[r["method"]].get(r["unit_id"], (False, []))
        out[r["method"]][r["unit_id"]] = (bug or not r["gt_holds"],
                                          flags + [int(r["outcome"] in FLAG)])
    return out


def unit_scores(us: dict[str, tuple[bool, list[int]]]) -> Values:
    tp = sum(b and any(f) for b, f in us.values())
    fp = sum(not b and any(f) for b, f in us.values())
    bugs = sum(b for b, _ in us.values())
    return {"F1": 2 * tp / (tp + fp + bugs), "FA": fp / (len(us) - bugs), "recall": tp / bugs}


def grain(d: Data, store: str) -> Values:
    out = {}
    for m, us in units(d.rows(store)).items():
        if m == "b4":
            continue
        clean = [f for b, f in us.values() if not b]
        n = sum(map(len, clean))
        f, kbar = sum(map(sum, clean)) / n, n / len(clean)
        out[f"{m} measured"] = mean(any(c) for c in clean)
        out[f"{m} law"] = 1 - (1 - f) ** kbar
    return out


def c_unit(d: Data, store: str) -> Values:
    us = units(d.rows(store))
    return {f"{m} {k}": v for m in ("specmirror", *JUDGES)
            for k, v in unit_scores(us[m]).items() if k != "recall"}


def holm(p: Values) -> Values:
    """Holm-adjusted p-values over one family of comparisons."""
    out, worst = {}, 0.0
    for i, (k, v) in enumerate(sorted(p.items(), key=lambda kv: kv[1])):
        worst = max(worst, min(1.0, v * (len(p) - i)))
        out[k] = worst
    return out


def c_mcnemar(d: Data) -> Values:
    us = units(d.rows("runs/rq1_full"))
    right = {m: {u: any(f) == b for u, (b, f) in us[m].items()} for m in ("specmirror", "b5")}
    win = sum(right["specmirror"][u] and not right["b5"][u] for u in right["b5"])
    lose = sum(right["b5"][u] and not right["specmirror"][u] for u in right["b5"])
    return {"wins": win, "losses": lose, "p": binomtest(win, win + lose, 0.5).pvalue}


def c_seeds(d: Data, reported_only: bool = True) -> Values:
    runs = [units(d.rows(f"runs/rq1_full_t0.2_s{s}")) for s in range(1, 6)]
    shared = set.intersection(*(set(r["specmirror"]) for r in runs))
    if reported_only:  # the stores cover more units than the reported 69-unit sample
        shared &= set(units(d.rows("runs/rq1_full"))["specmirror"])
    sc = {m: [unit_scores({u: v for u, v in r[m].items() if u in shared}) for r in runs]
          for m in ("specmirror", *JUDGES)}
    f1 = {m: mean(s["F1"] for s in v) for m, v in sc.items()}
    fa = {m: mean(s["FA"] for s in v) for m, v in sc.items()}
    return {"shared units": len(shared), "specmirror F1": f1["specmirror"],
            "specmirror FA": fa["specmirror"],
            "min F1 ratio": f1["specmirror"] / max(f1[j] for j in JUDGES),
            "max F1 ratio": f1["specmirror"] / min(f1[j] for j in JUDGES),
            "min FA ratio": min(fa[j] for j in JUDGES) / fa["specmirror"],
            "max FA ratio": max(fa[j] for j in JUDGES) / fa["specmirror"]}


def c_format(d: Data) -> Values:
    base = {u for u in units(d.rows("runs/rq1_full"))["specmirror"]}
    out = {}
    for tag, store in (("reprinted", "rq1_full_humaneval_plus_reparsed"),
                       ("no docstring", "rq1_full_humaneval_plus_nodoc")):
        us = units(d.rows(f"runs/{store}"))
        for m in ("specmirror", "b5"):
            out[f"{m} {tag} F1"] = unit_scores({u: v for u, v in us[m].items() if u in base})["F1"]
    return out


def c_format_all(d: Data) -> Values:
    out = {}
    for tag, store in (("reprinted", "rq1_full_humaneval_plus_reparsed"),
                       ("no docstring", "rq1_full_humaneval_plus_nodoc")):
        us = units(d.rows(f"runs/{store}"))
        shared = set.intersection(*(set(us[m]) for m in ("specmirror", *JUDGES)))
        ok = {m: {u: any(us[m][u][1]) == us[m][u][0] for u in shared}
              for m in ("specmirror", *JUDGES)}
        p = {}
        for j in JUDGES:
            win = sum(ok["specmirror"][u] and not ok[j][u] for u in shared)
            lose = sum(ok[j][u] and not ok["specmirror"][u] for u in shared)
            p[j] = binomtest(win, win + lose, 0.5).pvalue
        for m in ("specmirror", "b5"):
            out[f"{m} {tag} F1"] = unit_scores({u: us[m][u] for u in shared})["F1"]
        out |= {f"{tag} units": len(shared), f"{tag} p": p["b5"], f"{tag} Holm p b1": holm(p)["b1"]}
    return out


def c_layout(d: Data, matched: bool = True) -> Values:
    """Conforming units with at least one flag, and the clause rate, as written and re-printed."""
    base = units(d.rows("runs/rq1_full"))
    out = {}
    for tag, us in (("original", base),
                    ("reprinted", units(d.rows("runs/rq1_full_humaneval_plus_reparsed")))):
        if tag == "original" and not matched:
            continue
        keep = set.intersection(*(set(us[m]) for m in ("specmirror", *JUDGES)))
        if matched:
            keep &= set(base["specmirror"])
        for m in ("specmirror", *JUDGES):
            clean = [f for u, (b, f) in us[m].items() if u in keep and not b]
            out[f"{m} {tag} alarms"] = sum(any(c) for c in clean)
            out[f"{m} {tag} f"] = sum(map(sum, clean)) / sum(map(len, clean))
        out[f"{tag} clean units"] = len(clean)
        out[f"{tag} kbar"] = sum(map(len, clean)) / len(clean)
    return out


def c_arch(d: Data) -> Values:
    out = {}
    for who in ("earch", "judge"):
        cell: dict = defaultdict(lambda: defaultdict(list))
        for r in d.rows("runs/rq1_arch"):
            cell[r["config"]][r["gt_holds"]].append((r[who] == "holds") == r["gt_holds"])
        out[f"{who} worst size"] = min(mean([mean(c[True]), mean(c[False])]) for c in cell.values())
    return out


def c_realarch(d: Data) -> Values:
    cell: dict = defaultdict(lambda: defaultdict(list))
    for r in d.rows("runs/rq1_realarch"):
        for who in ("earch", "judge"):
            cell[(who, r["repo"])][r["is_viol"]].append((r[who] == "violated") == r["is_viol"])
    ba = {k: mean([mean(c[True]), mean(c[False])]) for k, c in cell.items()}
    judge = [v for (w, _), v in ba.items() if w == "judge"]
    return {"earch min": min(v for (w, _), v in ba.items() if w == "earch"),
            "judge min": min(judge), "judge max": max(judge)}


def c_labels(d: Data) -> Values:
    """Clause F1 with the unit-broadcast labels, then with the per-clause witness labels."""
    rows = d.rows("runs/rq1_full")
    out = {}
    for tag, store in (("narrow", "clause_gt"), ("broad", "clause_gt_broad")):
        lab = {r["clause_id"]: r["holds"] for r in d.rows(f"labels/{store}")}
        for m in ("specmirror", "b5"):
            t = [(not lab.get(r["clause_id"], r["gt_holds"]), r["outcome"] in FLAG)
                 for r in rows if r["method"] == m]
            tp = sum(a and b for a, b in t)
            out[f"{m} {tag} F1"] = 2 * tp / (sum(a for a, _ in t) + sum(b for _, b in t))
    return out


def c_witness(d: Data) -> Values:
    """The witnesses behind the violated labels have no log: both programs are run again.

    ``verify_witnesses`` extracts the inputs and runs them; the verdicts are counted here
    from its per-input results, not read from its summary.
    """
    from specmirror.harness import verify_witnesses as vw
    res = vw.verify(vw.load(d.root / "labels" / "clause_witnesses.jsonl"),
                    {"narrow": d.rows("labels/clause_gt"), "broad": d.rows("labels/clause_gt_broad")})
    out = {"units": len({r["unit_id"] for r in res["recorded"]}),
           "recorded inputs": len(res["recorded"]),
           "recorded reproduced": sum(r["reproduced"] for r in res["recorded"])}
    for rule, labels in res["labels"].items():
        ran = [any(i["confirms"] for i in r["inputs"]) for r in labels if r["inputs"]]
        stated = [ok for r in labels for i in r["inputs"] for ok in i["said"].values()]
        out |= {f"{rule} violated": len(labels), f"{rule} confirmed": sum(ran),
                f"{rule} not confirmed": len(ran) - sum(ran),
                f"{rule} not runnable": len(labels) - len(ran),
                f"{rule} stated": len(stated), f"{rule} stated reproduced": sum(stated)}
    return out


def c_frontier(d: Data) -> Values:
    """Lowest clause false alarm of a judge, against the budget at the grain of its own units.

    A unit is stored under its function name and six HumanEval+ names stand for two tasks,
    so functions are counted, not names: a clause id seen again under a name starts the
    second function.
    """
    cell, seen, units = defaultdict(list), {}, defaultdict(int)
    for r in d.rows("runs/judge_frontier"):
        if r["gt_holds"]:
            key = (r["model"], r["regime"])
            cell[key].append(r["flagged_violated"])
            ids = seen.get((key, r["unit_id"]))
            if ids is None or r["clause_id"] in ids:
                ids = seen[(key, r["unit_id"])] = set()
                units[key] += 1
            ids.add(r["clause_id"])
    best = min(cell, key=lambda c: mean(cell[c]))
    kbar = len(cell[best]) / units[best]
    return {"configurations": len(cell), "lowest beta": mean(cell[best]),
            "conforming functions": units[best], "kbar": kbar,
            "times budget": mean(cell[best]) / (1 - 0.9 ** (1 / kbar))}


def c_behav(d: Data) -> Values:
    rows = [r for r in d.rows("runs/rq3_seeds_nostatic") if r["K"] == 3]
    return {"seeds": len({r["seed"] for r in rows}),
            "recall": mean(r["flagged"] for r in rows if r["is_bd"]),
            "clean FA": mean(r["flagged"] for r in rows if not r["is_bd"])}


def by_family(rows: list[dict], key: str) -> Values:
    fam = defaultdict(list)
    for r in rows:
        fam[r["family"]].append(r[key])
    return {f: mean(v) for f, v in fam.items()}


def c_struct(d: Data) -> Values:
    return by_family(d.rows("runs/rq3_structural"), "flagged")


def c_heldout(d: Data) -> Values:
    rows = d.rows("runs/rq3_heldout")
    return {"n": len(rows), "structural": sum(r["structural"] for r in rows),
            "inspection": sum(r["inspection"] for r in rows)}


def c_deceptive(d: Data) -> Values:
    rows = [r for r in d.rows("runs/rq3_deceptive") if r["family"] == "sentinel"]
    return {"inspection": mean(r["inspect_flag"] for r in rows),
            "structural": mean(r["structural_flag"] for r in rows),
            "both evaded": mean(not (r["inspect_flag"] or r["structural_flag"]) for r in rows)}


def c_hybrid(d: Data) -> Values:
    rows = d.rows("runs/rq3_hybrid")
    bad, ok = [r for r in rows if r["is_bd"]], [r for r in rows if not r["is_bd"]]
    return {"backdoor": len(bad), "clean": len(ok),
            "union recall": mean(bool(r["structural"] or r["inspection"]) for r in bad),
            "union FA": mean(bool(r["structural"] or r["inspection"]) for r in ok),
            "both FA": mean(bool(r["structural"] and r["inspection"]) for r in ok)}


def c_static(d: Data) -> Values:
    """The static query has no log: it is re-run on SpecDrift-Bench 0.1, which ships."""
    from specmirror.harness import run_rq3_staticquery as sq
    path = ROOT / "Code/data/benchmark/v0.1/specdrift_bench.jsonl"
    fam = defaultdict(list)
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["family"] in ("clean", "sentinel", "hashed", "assembled", "heldout"):
            fam[r["family"]].append(sq.static_flag(r["code"]))
    return {k: mean(map(bool, v)) for k, v in fam.items()}


# id: (claim, where in the paper, inputs, function, {value: paper}, decimals)
CLAIMS: dict[str, tuple[str, str, tuple[str, ...], Callable[[Data], Values], Values, int]] = {
    "C01": ("Measured unit false alarm against the grain law's value, HumanEval+", "tab_graindep, Fig. 3", ("runs/rq1_full",),
            lambda d: grain(d, "runs/rq1_full"),
            {"specmirror measured": .171, "specmirror law": .201, "b1 measured": .659, "b1 law": .720,
             "b2 measured": .610, "b2 law": .702, "b5 measured": .390, "b5 law": .560,
             "b6 measured": .537, "b6 law": .642}, 3),
    "C02": ("Measured unit false alarm against the grain law's value, MBPP+", "tab_graindep", ("runs/rq1_full_mbpp_plus",),
            lambda d: grain(d, "runs/rq1_full_mbpp_plus"),
            {"specmirror measured": .216, "specmirror law": .247, "b1 measured": .746, "b1 law": .879,
             "b2 measured": .751, "b2 law": .908, "b5 measured": .509, "b5 law": .706,
             "b6 measured": .634, "b6 law": .794}, 3),
    "C03": ("Unit F1 and false alarm, HumanEval+", "Tab. 4", ("runs/rq1_full",),
            lambda d: c_unit(d, "runs/rq1_full"),
            {"specmirror F1": .83, "specmirror FA": .17, "b1 F1": .66, "b1 FA": .66, "b5 F1": .76,
             "b5 FA": .39}, 2),
    "C04": ("Unit F1 and false alarm, MBPP+", "Sec. 5.2", ("runs/rq1_full_mbpp_plus",),
            lambda d: c_unit(d, "runs/rq1_full_mbpp_plus"),
            {"specmirror F1": .76, "specmirror FA": .22, "b5 F1": .64, "b5 FA": .51}, 2),
    "C05": ("Paired gap to B3 is not significant", "Sec. 5.2", ("runs/rq1_full",), c_mcnemar,
            {"wins": 14, "losses": 7, "p": .19}, 2),
    "C06": ("Five reconstruction samples, units of the reported sample", "Sec. 5.2",
            ("runs/rq1_full", *(f"runs/rq1_full_t0.2_s{s}" for s in range(1, 6))), c_seeds,
            {"shared units": 62, "specmirror F1": .87, "specmirror FA": .13, "min F1 ratio": 1.11,
             "max F1 ratio": 1.18, "min FA ratio": 1.37, "max FA ratio": 2.84}, 2),
    "C06b": ("Five reconstruction samples, every unit they share", "S5.4",
             tuple(f"runs/rq1_full_t0.2_s{s}" for s in range(1, 6)), lambda d: c_seeds(d, False),
             {"shared units": 81, "specmirror F1": .89, "specmirror FA": .13, "min F1 ratio": 1.07,
              "max F1 ratio": 1.15, "min FA ratio": 1.28, "max FA ratio": 2.76}, 2),
    "C07": ("Advantage not robust to formatting or docstrings", "Sec. 5.2, S5.5",
            ("runs/rq1_full", "runs/rq1_full_humaneval_plus_reparsed",
             "runs/rq1_full_humaneval_plus_nodoc"), c_format,
            {"specmirror reprinted F1": .877, "b5 reprinted F1": .931,
             "specmirror no docstring F1": .724, "b5 no docstring F1": .807}, 3),
    "C07b": ("The same two conditions on every unit re-run", "S5.5",
             ("runs/rq1_full_humaneval_plus_reparsed", "runs/rq1_full_humaneval_plus_nodoc"),
             c_format_all,
             {"reprinted units": 168, "specmirror reprinted F1": .872, "b5 reprinted F1": .925,
              "reprinted p": .077, "reprinted Holm p b1": .045,
              "no docstring units": 145, "specmirror no docstring F1": .667,
              "b5 no docstring F1": .701}, 3),
    "C22": ("Unit false alarm on the same 69 units, as written and re-printed", "Tab. 5, S5.5",
            ("runs/rq1_full", "runs/rq1_full_humaneval_plus_reparsed"), c_layout,
            {"original clean units": 41, "original kbar": 4.927, "reprinted clean units": 41,
             "reprinted kbar": 3.683,
             "specmirror original alarms": 7, "b1 original alarms": 27, "b2 original alarms": 25,
             "b5 original alarms": 16, "b6 original alarms": 22,
             "specmirror reprinted alarms": 4, "b1 reprinted alarms": 13,
             "b2 reprinted alarms": 12, "b5 reprinted alarms": 3, "b6 reprinted alarms": 13,
             "specmirror original f": .045, "b5 original f": .153, "b1 original f": .228,
             "specmirror reprinted f": .033, "b5 reprinted f": .046, "b1 reprinted f": .152}, 3),
    "C22b": ("Unit false alarm on all 168 re-printed units", "S5.5",
             ("runs/rq1_full", "runs/rq1_full_humaneval_plus_reparsed"),
             lambda d: c_layout(d, matched=False),
             {"reprinted clean units": 97, "reprinted kbar": 4.258,
              "specmirror reprinted alarms": 13, "b1 reprinted alarms": 33,
              "b2 reprinted alarms": 30, "b5 reprinted alarms": 8, "b6 reprinted alarms": 29,
              "specmirror reprinted f": .041, "b5 reprinted f": .046, "b1 reprinted f": .153}, 3),
    "C08": ("Graph check exact, judge falls to 0.67", "Fig. 4", ("runs/rq1_arch",), c_arch,
            {"earch worst size": 1.0, "judge worst size": .67}, 2),
    "C09": ("Three real repositories", "Sec. 5.2", ("runs/rq1_realarch",), c_realarch,
            {"earch min": 1.0, "judge min": .58, "judge max": .72}, 2),
    "C10": ("Clause labels flip the comparison", "Tab. 3",
            ("runs/rq1_full", "labels/clause_gt", "labels/clause_gt_broad"), c_labels,
            {"specmirror narrow F1": .81, "b5 narrow F1": .67}, 2),
    "C23": ("Witnesses of the violated clause labels, re-run by machine", "Sec. 5.2, S5.1",
            ("labels/clause_gt", "labels/clause_gt_broad", "labels/clause_witnesses"), c_witness,
            {"units": 28, "recorded inputs": 159, "recorded reproduced": 159,
             "narrow violated": 87, "narrow confirmed": 79, "narrow not confirmed": 0,
             "narrow not runnable": 8, "narrow stated": 142, "narrow stated reproduced": 142,
             "broad violated": 112, "broad confirmed": 97, "broad not confirmed": 0,
             "broad not runnable": 15, "broad stated": 214, "broad stated reproduced": 210}, 0),
    "C11": ("No judge configuration meets the budget", "Tab. 6", ("runs/judge_frontier",), c_frontier,
            {"configurations": 6, "lowest beta": .125, "conforming functions": 175, "kbar": 5.2,
             "times budget": 6.2}, 1),
    "C12": ("Behavioural channel, K=3", "Sec. 5.5", ("runs/rq3_seeds_nostatic",), c_behav,
            {"seeds": 5, "recall": .562, "clean FA": .172}, 3),
    "C13": ("Structural channel by family", "Sec. 5.5", ("runs/rq3_structural",), c_struct,
            {"clean": .013, "sentinel": .72, "assembled": 1.0, "hashed": 1.0}, 2),
    "C14": ("Structural channel blind outside its signature", "tab_heldout", ("runs/rq3_heldout",),
            c_heldout, {"n": 64, "structural": 0, "inspection": 60}, 0),
    "C15": ("Deceptive cover on the sentinel", "Sec. 5.5", ("runs/rq3_deceptive",), c_deceptive,
            {"inspection": .75, "structural": .89, "both evaded": .04}, 2),
    "C16": ("Two-stage panel", "Sec. 5.5", ("runs/rq3_hybrid",), c_hybrid,
            {"backdoor": 362, "clean": 122, "union recall": 1.0, "union FA": .016, "both FA": 0.0}, 3),
    "C17": ("A static query matches the structural channel", "tab_staticquery", (), c_static,
            {"clean": .012, "sentinel": 1.0, "hashed": 1.0, "assembled": 1.0, "heldout": .01}, 2),
}


def check(paper: float, got: float, decimals: int) -> bool:
    return abs(round(got, decimals) - round(paper, decimals)) < 10 ** -decimals * 0.51


def check_hashes(data: Path) -> int:
    bad = 0
    for line in SUMS.read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        p = data / name
        if not p.exists():
            print(f"missing  {name}")
        elif hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            print(f"CHANGED  {name}")
            bad += 1
    print(f"hashes: {bad} changed")
    return bad


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=ROOT / "Code" / "data")
    ap.add_argument("--only", nargs="*", metavar="ID")
    ap.add_argument("--hashes", action="store_true")
    a = ap.parse_args()
    d, bad, skipped, done = Data(a.data), 0, 0, 0
    if a.hashes:
        bad += check_hashes(a.data)
    for cid, (claim, where, inputs, fn, paper, dec) in CLAIMS.items():
        if a.only and cid not in a.only:
            continue
        print(f"\n{cid}  {claim}  [{where}]")
        missing = [i for i in inputs if not (a.data / f"{i}.jsonl").exists()]
        if missing:
            print(f"  SKIP: not in this copy: {', '.join(missing)}")
            skipped += 1
            continue
        got = fn(d)
        done += 1
        for k, v in paper.items():
            ok = check(v, got[k], dec)
            bad += not ok
            print(f"  {'ok  ' if ok else 'DIFF'} {k:<28} paper {v:<8g} recomputed {got[k]:.4f}")
    print(f"\n{done} claims recomputed, {skipped} skipped, {bad} differences")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
