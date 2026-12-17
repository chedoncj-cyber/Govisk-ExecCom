# Corpus Auto-Refresh Workflow

## Objective
Automatically refresh all Intelligence Corpus and Regional Regulatory Corpus scrapers twice daily, capturing source snapshots and logging any failures to the Admin Error Box.

## Schedule
| Time (UTC) | Corpora refreshed |
|---|---|
| 06:05 | Intel Corpus (Sanctions, CISA KEV, ICO, FCA Policy, FCA Register, GLEIF, Basel AML) + All Regional Regulators |
| 18:05 | Same as above |

## Trigger Points
- **Automatic**: `_corpus_refresh_loop()` background task started in `_lifespan()` in `api/gateway.py`
- **Manual (Admin)**: POST `/api/admin/corpus-refresh` from any admin session, or Ingest Now button in portal
- **Manual (CLI)**: `python tools/corpus/intel_scraper_runner.py --source all`
- **Regional only**: `python tools/corpus/regional/runner.py --region all`

## Sources and URLs
| Source | Regulator/Data | URL |
|---|---|---|
| sanctions | OFSI + FATF | gov.uk / fatf-gafi.org |
| cisa | CISA KEV | cisa.gov |
| ico | ICO Enforcement | ico.org.uk |
| fca_policy | FCA Publications | fca.org.uk |
| fca_register | FCA Register | register.fca.org.uk |
| gleif | GLEIF LEI | api.gleif.org |
| basel | Basel AML Index | index.baselgovernance.org |
| regional / north_america | SEC, FinCEN, FINTRAC | sec.gov / fintrac-canafe.canada.ca |
| regional / europe | EBA, ESMA, BaFin, AMF, FI_SE | eba.europa.eu / esma.europa.eu / bafin.de |
| regional / asia_pacific | MAS, ASIC, SFC HK, SEBI | mas.gov.sg / asic.gov.au / sfc.hk |
| regional / middle_east | DFSA, FSRA, CMA SA, CBB | dfsa.ae / fsra.ae / cma.org.sa |
| regional / africa | FSCA, CBN, CMA KE | fsca.co.za / cbn.gov.ng / cma.or.ke |
| regional / latam | CVM, SFC CO, CMF CL | gov.br/cvm / superfinanciera.gov.co |
| regional / offshore | CIMA, BMA, FSC BVI | cima.ky / bma.bm / bvifsc.vg |

## Snapshot Storage
Every successful ingest writes to `.tmp/ingest_snapshots.jsonl`:
```json
{
  "ts": "2026-12-17T06:05:12Z",
  "source": "sanctions",
  "source_url": "https://www.gov.uk/...",
  "records": 847,
  "sample": [...],
  "status": "success",
  "error": ""
}
```

## Error Handling
- All scraper errors → `.tmp/platform_errors.jsonl`
- Visible in Admin Error Box (portal, below Generated Reports)
- Admin can mark errors as resolved from the portal
- Log file scanned for recent ERROR/WARNING lines on each portal load

## Recovery
1. If a scraper fails: error logged, all other scrapers continue
2. If network unavailable: error logged, next scheduled run will retry
3. If DB locked: SQLite retry with `check_same_thread=False`; error logged if fails

## Viewing Results
- **Snapshots**: Admin Error Box → "Recent Corpus Ingests"
- **Stats**: Intelligence Corpus stat bar (auto-updates after ingest)
- **Search**: Intelligence Corpus tabs — Sanctions Screen, Global Regulators, etc.
- **API**: `GET /api/admin/ingest-snapshots`, `GET /api/intel-corpus/stats`
