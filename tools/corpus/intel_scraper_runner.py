"""
GovRisk Intelligence Corpus — unified CLI runner
Runs all intel scrapers in sequence (or individually by --source flag).

Usage:
  python tools/corpus/intel_scraper_runner.py --source all
  python tools/corpus/intel_scraper_runner.py --source sanctions
  python tools/corpus/intel_scraper_runner.py --source cisa
  python tools/corpus/intel_scraper_runner.py --source ico
  python tools/corpus/intel_scraper_runner.py --source fca_policy
  python tools/corpus/intel_scraper_runner.py --source fca_register
  python tools/corpus/intel_scraper_runner.py --source gleif
  python tools/corpus/intel_scraper_runner.py --source basel
  python tools/corpus/intel_scraper_runner.py --source opencorporates
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

SOURCES: dict[str, str] = {
    "sanctions":              "corpus.sanctions_scraper",
    "cisa":                   "corpus.cisa_scraper",
    "ico":                    "corpus.ico_scraper",
    "fca_policy":             "corpus.fca_policy_scraper",
    "fca_handbook":           "corpus.fca_handbook_scraper",
    "fca_register":           "corpus.fca_register_scraper",
    "fca_enforcement":        "corpus.fca_enforcement_scraper",
    "regional_enforcement":   "corpus.regional_enforcement_scraper",
    "gleif":                  "corpus.gleif_scraper",
    "basel":                  "corpus.basel_scraper",
    "opencorporates":         "corpus.basel_scraper",
    "regional":               "corpus.regional.runner",
}

RUN_FN: dict[str, str] = {
    "sanctions":              "run_sanctions",
    "cisa":                   "run_cisa",
    "ico":                    "run_ico",
    "fca_policy":             "run_fca_policy",
    "fca_handbook":           "run_fca_handbook",
    "fca_register":           "run_fca_register",
    "fca_enforcement":        "run_fca_enforcement",
    "regional_enforcement":   "run_regional_enforcement",
    "gleif":                  "run_gleif",
    "basel":                  "run_basel",
    "opencorporates":         "run_opencorporates",
    "regional":               "run_all_regions",
}


async def run_source(source: str, limit: int = 0) -> int:
    module_name = SOURCES[source]
    fn_name     = RUN_FN[source]

    import importlib
    mod = importlib.import_module(module_name)
    fn  = getattr(mod, fn_name)
    return await fn(limit=limit)


async def run_all(limit: int = 0) -> dict[str, int]:
    results: dict[str, int] = {}
    for source in SOURCES:
        try:
            print(f"\n── Running: {source} ──")
            n = await run_source(source, limit=limit)
            results[source] = n
            print(f"   {source}: {n} records")
        except Exception as e:
            print(f"   {source}: FAILED — {e}")
            results[source] = -1
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GovRisk Intelligence Corpus ingestion runner")
    parser.add_argument("--source", default="all", choices=list(SOURCES) + ["all"])
    parser.add_argument("--limit", type=int, default=0, help="Max records per source (0=unlimited)")
    args = parser.parse_args()

    if args.source == "all":
        results = asyncio.run(run_all(limit=args.limit))
        total = sum(v for v in results.values() if v >= 0)
        print(f"\nTotal records ingested: {total}")
    else:
        n = asyncio.run(run_source(args.source, limit=args.limit))
        print(f"\n{args.source}: {n} records ingested")
