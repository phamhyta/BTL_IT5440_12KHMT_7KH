"""Human clause labels (R10): draw the sample, write blind sheets, compute agreement.

The clause labels of the first round come from two AI-assisted passes (kappa 0.94 between
passes), so they say how consistent the procedure is, not whether people agree with it. This
module supports the check the preregistration fixes: two people label the same random sample
of clauses independently, and we report human-human and human-AI Cohen's kappa.

  sample  draw a stratified random sample (seed 0) of clauses with an AI label, and write
          one CSV per annotator to data/labels/human/. The sheets are blind: no AI label,
          no unit id that reveals whether the unit was injected, and a different order for
          each annotator. A key file maps item ids back to clauses.
  kappa   read the two filled sheets and print kappa A-B, A-AI, B-AI with 95% bootstrap
          intervals; items either annotator marked ``unclear`` are counted and excluded.

The sheets contain model-reconstructed clauses, which are not released, so they stay in the
git-ignored ``data/labels/``. Zero API calls.

  uv run python -m specmirror.harness.human_labels sample [--n 120]
  uv run python -m specmirror.harness.human_labels kappa
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

from specmirror.metrics import cohens_kappa

LABELS = Path("data/labels")
OUT = LABELS / "human"
VALID = {"holds", "violated", "unclear"}


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def sample(n: int = 120, seed: int = 0) -> list[dict]:
    """Stratify by AI label and by unit kind, so violated clauses and clean units are both
    represented even though most clauses of injected units are violated."""
    ai = {r["clause_id"]: r["holds"] for r in _jsonl(LABELS / "clause_gt.jsonl")}
    text = {r["clause_id"]: r for r in _jsonl(LABELS / "clause_text.jsonl")}
    pool = [cid for cid in sorted(ai) if cid in text]
    strata: dict = {}
    for cid in pool:
        kind = text[cid]["unit_id"].rsplit("_", 1)[-1]
        strata.setdefault((kind, ai[cid]), []).append(cid)
    rng = random.Random(seed)
    per = max(1, n // len(strata))
    chosen: list[str] = []
    for key in sorted(strata, key=str):
        ids = strata[key][:]
        rng.shuffle(ids)
        chosen += ids[:per]
    rest = [c for c in pool if c not in set(chosen)]
    rng.shuffle(rest)
    chosen += rest[: max(0, n - len(chosen))]
    return [{"clause_id": c, "ai_holds": ai[c], "code": text[c]["code"],
             "clause_text": text[c]["clause_text"]} for c in chosen]


def write_sheets(items: list[dict], seed: int = 0) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    key = [{"item": f"I{i:03d}", "clause_id": it["clause_id"], "ai_holds": it["ai_holds"]}
           for i, it in enumerate(items)]
    (OUT / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    for who, s in (("A", seed + 1), ("B", seed + 2)):
        order = list(range(len(items)))
        random.Random(s).shuffle(order)
        with (OUT / f"sheet_{who}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["item", "code", "clause", "label (holds/violated/unclear)", "note"])
            for i in order:
                w.writerow([key[i]["item"], items[i]["code"], items[i]["clause_text"], "", ""])
    print(f"wrote {len(items)} items to {OUT}/sheet_A.csv, sheet_B.csv and key.json")


def read_sheet(p: Path) -> dict[str, str]:
    with p.open(encoding="utf-8") as f:
        rows = list(csv.reader(f))[1:]
    out = {}
    for r in rows:
        lab = r[3].strip().lower()
        if lab not in VALID:
            raise SystemExit(f"{p}: item {r[0]} has label {r[3]!r}; use holds/violated/unclear")
        out[r[0]] = lab
    return out


def _boot(a: list[bool], b: list[bool], n: int = 2000, seed: int = 0) -> tuple[float, float]:
    rng = random.Random(seed)
    idx = range(len(a))
    ks = []
    for _ in range(n):
        d = [rng.choice(idx) for _ in idx]
        k, _ = cohens_kappa([a[i] for i in d], [b[i] for i in d])
        if k == k:
            ks.append(k)
    ks.sort()
    return ks[int(0.025 * len(ks))], ks[min(len(ks) - 1, int(0.975 * len(ks)))]


def agreement(a: dict[str, str], b: dict[str, str], key: list[dict]) -> dict:
    ai = {k["item"]: k["ai_holds"] for k in key}
    items = sorted(set(a) & set(b) & set(ai))
    unclear = [i for i in items if "unclear" in (a[i], b[i])]
    kept = [i for i in items if i not in set(unclear)]
    A = [a[i] == "holds" for i in kept]
    B = [b[i] == "holds" for i in kept]
    AI = [bool(ai[i]) for i in kept]
    res = {"n_items": len(items), "n_unclear": len(unclear), "n_used": len(kept)}
    for name, (x, y) in {"A-B": (A, B), "A-AI": (A, AI), "B-AI": (B, AI)}.items():
        k, raw = cohens_kappa(x, y)
        lo, hi = _boot(x, y)
        res[name] = {"kappa": k, "agreement": raw, "ci": [lo, hi]}
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["sample", "kappa"])
    ap.add_argument("--n", type=int, default=120)
    a = ap.parse_args()
    if a.cmd == "sample":
        write_sheets(sample(a.n))
        return
    key = json.loads((OUT / "key.json").read_text(encoding="utf-8"))
    res = agreement(read_sheet(OUT / "sheet_A.csv"), read_sheet(OUT / "sheet_B.csv"), key)
    (OUT / "agreement.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(f"{res['n_used']} items used ({res['n_unclear']} unclear excluded of {res['n_items']})")
    for name in ("A-B", "A-AI", "B-AI"):
        r = res[name]
        print(f"  {name:5} kappa {r['kappa']:.3f} [{r['ci'][0]:.3f}, {r['ci'][1]:.3f}]  "
              f"raw agreement {r['agreement']:.3f}")


if __name__ == "__main__":
    main()
