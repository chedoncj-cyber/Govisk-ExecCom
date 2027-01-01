"""
report_eval.py — automated report-correctness scorer for GovRisk reports.

Purpose: make report correctness MEASURED, not guessed. Produces a 0-100 score
per report plus an aggregate across regions, broken down into automatable
dimensions that need no hand-labelling:

  regional    — the report cites the CORRECT regulator(s) for its region and does
                NOT present another region's exclusive regulator as the local one
                (e.g. an "FCA" citation inside a North-America report).
  grounding   — factual sentences (money/%, dates, proper-noun claims) are backed
                by a citation or an inline source URL.
  freshness   — referenced years fall within the expected recency window.
  no_refusal  — no LLM refusal / stale-knowledge-cutoff boilerplate leaked in.
  structure   — the required sections for the report type are present.

Region -> regulator truth is reused from regional_controls_seed.REGIONAL_CONTROLS
(authoritative, curated). This is the baseline scorer the cite-or-omit +
verification layer and provider-gating are measured against.

CLI:
  python tools/report_eval.py --file report.json        # {text, region, report_type, citations?}
  python tools/report_eval.py --dir path/to/reports/    # batch, prints aggregate %
"""
from __future__ import annotations

import os
import re
import sys
import json
import argparse
from datetime import date

# ── Refusal / stale-cutoff boilerplate that must never reach a report ──────────
REFUSAL_PATTERNS = [
    r"as an ai\b", r"\bi cannot provide\b", r"\bi can't provide\b", r"\bi am unable to\b",
    r"\bi'm unable to\b", r"knowledge (was|is) (last )?updated", r"\bknowledge cutoff\b",
    r"\bi do not have access to\b", r"\bi don't have access to\b", r"\bas a language model\b",
    r"\bmy training data\b", r"\bi cannot browse\b", r"\bunable to access real-?time\b",
    r"\bno access to (real-?time|live|current)\b",
]
_REFUSAL_RE = re.compile("|".join(REFUSAL_PATTERNS), re.IGNORECASE)

_URL_RE = re.compile(r"https?://[^\s)>\]]+", re.IGNORECASE)
_YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")
_MONEY_RE = re.compile(r"[£$€]\s?\d|\b\d+(\.\d+)?\s?(%|bps|million|billion|bn|m\b)", re.IGNORECASE)
_PROPER_RE = re.compile(r"\b([A-Z][a-zA-Z&]+(?:\s+[A-Z][a-zA-Z&]+){1,4})\b")


def _tools_dir() -> str:
    return os.path.dirname(os.path.abspath(__file__))


def region_regulators() -> dict:
    """{slug: {"abbrev": {...}, "names": {...}}} from the curated controls seed."""
    sys.path.insert(0, _tools_dir())
    from regional_controls_seed import REGIONAL_CONTROLS
    out: dict[str, dict] = {}
    for slug, bodies in REGIONAL_CONTROLS.items():
        abbr, names = set(), set()
        for b in bodies:
            if b.get("body"):
                abbr.add(b["body"].strip())
            if b.get("full"):
                names.add(b["full"].strip())
        out[slug] = {"abbrev": abbr, "names": names}
    return out


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text or "") if s.strip()]


def _is_factual(s: str) -> bool:
    return bool(_MONEY_RE.search(s) or _YEAR_RE.search(s)
                or (len(_PROPER_RE.findall(s)) >= 1 and len(s) > 40))


def score_report(text: str, *, region: str = "", report_type: str = "",
                 citations: list | None = None, required_sections: list | None = None) -> dict:
    text = text or ""
    citations = citations or []
    low = text.lower()
    reg_map = region_regulators()
    own = reg_map.get(region, {"abbrev": set(), "names": set()})
    own_abbr = {a.upper() for a in own["abbrev"]}

    # ── regional correctness ──────────────────────────────────────────────────
    foreign_abbr: set[str] = set()
    for slug, v in reg_map.items():
        if slug == region:
            continue
        for a in v["abbrev"]:
            foreign_abbr.add(a.upper())
    # only treat as foreign if it's NOT also one of our own regulators
    foreign_only = {a for a in foreign_abbr if a not in own_abbr and len(a) >= 3}
    toks = set(re.findall(r"\b[A-Z]{2,6}\b", text))
    own_hit = bool(own_abbr & toks) if own_abbr else True
    foreign_hits = sorted(foreign_only & toks)
    if not region:
        regional = 1.0
    else:
        regional = 1.0
        if not own_hit:
            regional -= 0.5                       # never names its own regulator
        regional -= min(0.5, 0.25 * len(foreign_hits))  # names another region's regulator
        regional = max(0.0, regional)

    # ── grounding ───────────────────────────────────────────────────────────
    sents = _sentences(text)
    factual = [s for s in sents if _is_factual(s)]
    url_count = len(set(_URL_RE.findall(text))) + len([c for c in citations if str(c).strip()])
    if not factual:
        grounding = 1.0 if not text.strip() else 0.6  # nothing to ground / thin content
    else:
        # one credible source per ~3 factual claims is the target ratio
        target = max(1, round(len(factual) / 3))
        grounding = min(1.0, url_count / target)

    # ── freshness ─────────────────────────────────────────────────────────────
    years = [int(y) for y in _YEAR_RE.findall(text)]
    # _YEAR_RE groups the century; re-extract full years
    years = [int(m.group(0)) for m in _YEAR_RE.finditer(text)]
    cur = date.today().year
    if not years:
        freshness = 0.7
    else:
        newest = max(years)
        freshness = 1.0 if newest >= cur - 1 else (0.7 if newest >= cur - 3 else 0.4)

    # ── no-refusal / no stale-cutoff ───────────────────────────────────────────
    refusals = _REFUSAL_RE.findall(text)
    no_refusal = 1.0 if not refusals else max(0.0, 1.0 - 0.5 * len(refusals))

    # ── structure ───────────────────────────────────────────────────────────
    if required_sections:
        present = sum(1 for sec in required_sections if sec.lower() in low)
        structure = present / len(required_sections)
    else:
        structure = 1.0

    weights = {"regional": 0.30, "grounding": 0.30, "freshness": 0.12,
               "no_refusal": 0.18, "structure": 0.10}
    subs = {"regional": regional, "grounding": grounding, "freshness": freshness,
            "no_refusal": no_refusal, "structure": structure}
    overall = round(100 * sum(subs[k] * w for k, w in weights.items()), 1)

    return {
        "overall": overall,
        "subscores": {k: round(v, 3) for k, v in subs.items()},
        "weights": weights,
        "signals": {
            "region": region, "report_type": report_type,
            "factual_sentences": len(factual), "source_count": url_count,
            "own_regulator_named": own_hit, "foreign_regulators_named": foreign_hits,
            "refusal_hits": len(refusals), "newest_year": (max(years) if years else None),
        },
    }


def score_batch(reports: list[dict]) -> dict:
    scored = []
    for r in reports:
        s = score_report(r.get("text", ""), region=r.get("region", ""),
                         report_type=r.get("report_type", ""),
                         citations=r.get("citations"), required_sections=r.get("required_sections"))
        s["id"] = r.get("id") or f"{r.get('report_type','report')}:{r.get('region','')}"
        scored.append(s)
    if not scored:
        return {"count": 0, "mean_overall": 0.0, "reports": []}
    mean = round(sum(s["overall"] for s in scored) / len(scored), 1)
    agg: dict[str, float] = {}
    for k in ("regional", "grounding", "freshness", "no_refusal", "structure"):
        agg[k] = round(sum(s["subscores"][k] for s in scored) / len(scored), 3)
    return {"count": len(scored), "mean_overall": mean, "mean_subscores": agg, "reports": scored}


def _main(argv=None):
    ap = argparse.ArgumentParser(description="GovRisk report-correctness scorer")
    ap.add_argument("--file", help="single report JSON {text, region, report_type, citations?}")
    ap.add_argument("--dir", help="directory of report JSON files (batch)")
    args = ap.parse_args(argv)
    reports = []
    if args.file:
        reports.append(json.load(open(args.file, encoding="utf-8")))
    if args.dir:
        for fn in os.listdir(args.dir):
            if fn.endswith(".json"):
                reports.append(json.load(open(os.path.join(args.dir, fn), encoding="utf-8")))
    if not reports:
        ap.error("provide --file or --dir")
    res = score_batch(reports)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
