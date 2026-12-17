"""
Regional Regulatory Corpus Runner
Orchestrates all 6 regional scraper modules covering 25+ regulators across all platform regions.
CLI: python tools/corpus/regional/runner.py [--region all|north_america|europe|asia_pacific|middle_east|africa|latam|offshore] [--limit N]
"""
from __future__ import annotations
import asyncio, argparse, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from corpus.regional.north_america import run_north_america
from corpus.regional.europe       import run_europe
from corpus.regional.asia_pacific import run_asia_pacific
from corpus.regional.middle_east  import run_middle_east
from corpus.regional.africa       import run_africa
from corpus.regional.latam        import run_latam
from corpus.regional.offshore     import run_offshore

REGIONAL_RUNNERS = {
    "north_america": run_north_america,
    "europe":        run_europe,
    "asia_pacific":  run_asia_pacific,
    "middle_east":   run_middle_east,
    "africa":        run_africa,
    "latam":         run_latam,
    "offshore":      run_offshore,
}


async def run_all_regions(limit: int = 0) -> int:
    total = 0
    for name, fn in REGIONAL_RUNNERS.items():
        try:
            n = await fn(limit=limit)
            total += n
            print(f"  [{name}] +{n}")
        except Exception as e:
            print(f"  [{name}] ERROR: {e}")
    print(f"\n[Regional Total] {total} regulatory actions stored")
    return total


async def run_region(region: str, limit: int = 0) -> int:
    fn = REGIONAL_RUNNERS.get(region)
    if not fn:
        print(f"Unknown region: {region}. Available: {', '.join(REGIONAL_RUNNERS)}")
        return 0
    return await fn(limit=limit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Regional regulatory corpus runner")
    parser.add_argument("--region", default="all", choices=["all"] + list(REGIONAL_RUNNERS.keys()))
    parser.add_argument("--limit", type=int, default=0, help="Max records per region (0=unlimited)")
    args = parser.parse_args()

    if args.region == "all":
        asyncio.run(run_all_regions(limit=args.limit))
    else:
        asyncio.run(run_region(args.region, limit=args.limit))
