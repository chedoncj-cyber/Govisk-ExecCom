"""
GovRisk Corpus Builder
CLI orchestrator that runs all regulatory scrapers and indexes chunks into Qdrant.

Usage:
    python tools/corpus_builder.py --all                           # run all scrapers
    python tools/corpus_builder.py --source fca                    # UK FCA only
    python tools/corpus_builder.py --source eu                     # EU regulators only
    python tools/corpus_builder.py --source global                 # FATF, BIS, IOSCO, FSB
    python tools/corpus_builder.py --source apac                   # MAS, HKMA, ASIC, RBI
    python tools/corpus_builder.py --source americas               # SEC, CFTC, FINRA
    python tools/corpus_builder.py --source africa                 # CBN, SARB, GAFILAT
    python tools/corpus_builder.py --source seed-eu                # EU handbook AI seed (MiFID/DORA/AMLD6)
    python tools/corpus_builder.py --source seed-apac              # APAC handbook AI seed (MAS/HKMA/ASIC/RBI)
    python tools/corpus_builder.py --source seed-americas          # Americas handbook AI seed (SEC/CFTC/FinCEN)
    python tools/corpus_builder.py --source seed-africa            # Africa handbook AI seed (CBN/SARB/FSCA)
    python tools/corpus_builder.py --source seed-middle-east       # MENA handbook AI seed (DFSA/ADGM/SAMA)
    python tools/corpus_builder.py --source seed-south-asia        # South Asia (RBI/SEBI/SBP/SECP)
    python tools/corpus_builder.py --source seed-southeast-asia    # SE Asia (MAS/BNM/OJK/BOT/BSP)
    python tools/corpus_builder.py --source seed-eastern-europe    # Eastern Europe (KNF/CNB/BNR/NBU)
    python tools/corpus_builder.py --source seed-nordic-baltic     # Nordic & Baltic (FI/Fin-FSA/FKTK/LB)
    python tools/corpus_builder.py --source seed-caribbean         # Caribbean (CIMA/BMA/BVIFSC)
    python tools/corpus_builder.py --source seed-oceania           # Oceania (ASIC/APRA/AUSTRAC/RBNZ)
    python tools/corpus_builder.py --source seed-central-america   # Central America (SUGEF/SBP/SSF)
    python tools/corpus_builder.py --source seed-north-africa      # North Africa (CBE/BAM/BCT)
    python tools/corpus_builder.py --source seed-west-africa       # West Africa (CBN/BoG/BCEAO)
    python tools/corpus_builder.py --source seed-east-africa       # East Africa (CBK/BNR/NBE/BoU)
    python tools/corpus_builder.py --source seed-southern-africa   # Southern Africa (SARB/FSCA/NAMFISA)
    python tools/corpus_builder.py --source seed-central-africa    # Central Africa (BEAC/COBAC/BCC)
    python tools/corpus_builder.py --source seed-central-asia      # Central Asia (NBK/AFSA/CBU)
    python tools/corpus_builder.py --source seed-caucasus          # Caucasus (NBG/CBA/CBAR)
    python tools/corpus_builder.py --source seed-indian-ocean      # Indian Ocean (BOM/FSC/CBS)
    python tools/corpus_builder.py --source seed-pacific-islands   # Pacific Islands (RBF/BPNG/VFSC)
    python tools/corpus_builder.py --source seed-regional-all      # All 21 regional handbook AI seeds
    python tools/corpus_builder.py --status                        # show corpus stats
    python tools/corpus_builder.py --reindex                       # re-embed and re-index existing chunks
"""

import argparse
import asyncio
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(Path(__file__).parent))

from corpus.scraper_base import corpus_stats, load_corpus_chunks
from corpus.fca_scraper import FCAHandbookScraper, FCAFinalNoticesScraper
from corpus.eu_scraper import EUScraper
from corpus.global_scraper import GlobalScraper
from corpus.apac_scraper import APACScraper
from corpus.americas_scraper import AmericasScraper
from corpus.africa_scraper import AfricaLatAmScraper
from corpus.perplexity_seeder import PerplexityCorpusSeeder, GlobalPerplexitySeeder, Round2Seeder
from corpus.regional_handbook_seeder import (
    EUHandbookSeeder,
    APACHandbookSeeder,
    AmericasHandbookSeeder,
    AfricaHandbookSeeder,
    MiddleEastHandbookSeeder,
    SouthAsiaHandbookSeeder,
    SoutheastAsiaHandbookSeeder,
    EasternEuropeHandbookSeeder,
    NordicBalticHandbookSeeder,
    CaribbeanHandbookSeeder,
    OceaniaHandbookSeeder,
    CentralAmericaHandbookSeeder,
    NorthAfricaHandbookSeeder,
    WestAfricaHandbookSeeder,
    EastAfricaHandbookSeeder,
    SouthernAfricaHandbookSeeder,
    CentralAfricaHandbookSeeder,
    CentralAsiaHandbookSeeder,
    CaucasusHandbookSeeder,
    IndianOceanHandbookSeeder,
    PacificIslandsHandbookSeeder,
)


SCRAPERS = {
    # 'seed' uses AI connector to generate corpus from specific rule queries
    # This is the primary source for JS-rendered sites (FCA Handbook, FATF)
    "seed":               [PerplexityCorpusSeeder, GlobalPerplexitySeeder],
    # 'seed2' adds GRC, country risk, Africa/APAC/Americas specifics, global standards
    "seed2":              [Round2Seeder],
    # Regional handbook seeders — AI-sourced authoritative handbook text per region
    "seed-eu":              [EUHandbookSeeder],
    "seed-apac":            [APACHandbookSeeder],
    "seed-americas":        [AmericasHandbookSeeder],
    "seed-africa":          [AfricaHandbookSeeder],
    "seed-middle-east":     [MiddleEastHandbookSeeder],
    "seed-south-asia":      [SouthAsiaHandbookSeeder],
    "seed-southeast-asia":  [SoutheastAsiaHandbookSeeder],
    "seed-eastern-europe":  [EasternEuropeHandbookSeeder],
    "seed-nordic-baltic":   [NordicBalticHandbookSeeder],
    "seed-caribbean":       [CaribbeanHandbookSeeder],
    "seed-oceania":         [OceaniaHandbookSeeder],
    "seed-central-america": [CentralAmericaHandbookSeeder],
    "seed-north-africa":    [NorthAfricaHandbookSeeder],
    "seed-west-africa":     [WestAfricaHandbookSeeder],
    "seed-east-africa":     [EastAfricaHandbookSeeder],
    "seed-southern-africa": [SouthernAfricaHandbookSeeder],
    "seed-central-africa":  [CentralAfricaHandbookSeeder],
    "seed-central-asia":    [CentralAsiaHandbookSeeder],
    "seed-caucasus":        [CaucasusHandbookSeeder],
    "seed-indian-ocean":    [IndianOceanHandbookSeeder],
    "seed-pacific-islands": [PacificIslandsHandbookSeeder],
    "seed-regional-all":    [
        EUHandbookSeeder, APACHandbookSeeder, AmericasHandbookSeeder,
        AfricaHandbookSeeder, MiddleEastHandbookSeeder,
        SouthAsiaHandbookSeeder, SoutheastAsiaHandbookSeeder, EasternEuropeHandbookSeeder,
        NordicBalticHandbookSeeder, CaribbeanHandbookSeeder, OceaniaHandbookSeeder,
        CentralAmericaHandbookSeeder, NorthAfricaHandbookSeeder, WestAfricaHandbookSeeder,
        EastAfricaHandbookSeeder, SouthernAfricaHandbookSeeder, CentralAfricaHandbookSeeder,
        CentralAsiaHandbookSeeder, CaucasusHandbookSeeder, IndianOceanHandbookSeeder,
        PacificIslandsHandbookSeeder,
    ],
    # Web scrapers — live regulatory data from public sources
    "fca":                [FCAHandbookScraper, FCAFinalNoticesScraper],
    "eu":                 [EUScraper],
    "global":             [GlobalScraper],
    "apac":               [APACScraper],
    "americas":           [AmericasScraper],
    "africa":             [AfricaLatAmScraper],
}


async def run_scraper(scraper_cls, dry_run: bool = False) -> int:
    """Run a single scraper and save chunks to disk."""
    scraper = scraper_cls()
    name = scraper_cls.__name__
    print(f"\n[{name}] Starting...")
    count = 0
    try:
        async for chunk in scraper.scrape():
            if not dry_run:
                scraper._save_chunk(chunk)
            count += 1
            if count % 20 == 0:
                print(f"  [{name}] {count} chunks...")
    except Exception as e:
        try:
            print(f"  [{name}] ERROR: {e!s:.200}")
        except Exception:
            print(f"  [{name}] ERROR (unprintable)")
    print(f"  [{name}] Done — {count} chunks")
    return count


async def index_to_qdrant(batch_size: int = 50) -> dict:
    """
    Load all corpus chunks from disk and embed+upsert into Qdrant.
    Uses the govisk_embedder and govisk_qdrant modules.
    """
    from govisk_embedder import embed_texts
    from govisk_qdrant import upsert_chunks, ensure_collection

    ensure_collection(recreate=True)  # always recreate to match current embedder dim
    chunks = load_corpus_chunks()
    if not chunks:
        return {"indexed": 0, "error": "No chunks found in .corpus/"}

    total = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        texts = [c.text for c in batch]
        try:
            vectors = embed_texts(texts)
            upsert_chunks([c.to_dict() for c in batch], vectors)
            total += len(batch)
            print(f"  Indexed {total}/{len(chunks)} chunks...")
        except Exception as e:
            print(f"  Batch {i//batch_size} failed: {e}")

    return {"indexed": total, "total_chunks": len(chunks)}


async def main():
    parser = argparse.ArgumentParser(description="GovRisk Corpus Builder")
    parser.add_argument("--all", action="store_true", help="Run all scrapers")
    parser.add_argument("--source", choices=list(SCRAPERS.keys()),
                        help="Run one source. 'seed' for FCA+FATF, 'seed-regional-all' for all regional handbooks")
    parser.add_argument("--index", action="store_true", help="Embed and index to Qdrant after scraping")
    parser.add_argument("--reindex", action="store_true", help="Re-index all existing chunks to Qdrant")
    parser.add_argument("--status", action="store_true", help="Show corpus statistics")
    parser.add_argument("--dry-run", action="store_true", help="Scrape but don't save")
    args = parser.parse_args()

    if args.status:
        stats = corpus_stats()
        print(f"\n=== GovRisk Corpus Status ===")
        print(f"Total chunks: {stats['total_chunks']}")
        for jur, n in sorted(stats['by_jurisdiction'].items()):
            print(f"  {jur}: {n}")
        return

    if args.reindex:
        print("Re-indexing all corpus chunks to Qdrant...")
        result = await index_to_qdrant()
        print(f"Indexed: {result}")
        return

    # Determine which scrapers to run
    scraper_classes = []
    if args.all:
        for classes in SCRAPERS.values():
            scraper_classes.extend(classes)
    elif args.source:
        scraper_classes = SCRAPERS[args.source]
    else:
        parser.print_help()
        return

    total_chunks = 0
    for cls in scraper_classes:
        n = await run_scraper(cls, dry_run=args.dry_run)
        total_chunks += n

    print(f"\n=== Scraping complete: {total_chunks} chunks ===")

    if (args.index or args.all) and not args.dry_run:
        print("\nIndexing to Qdrant...")
        result = await index_to_qdrant()
        print(f"Indexing result: {result}")

    # Print final status
    stats = corpus_stats()
    print(f"\n=== Final corpus status: {stats['total_chunks']} total chunks ===")


if __name__ == "__main__":
    asyncio.run(main())
