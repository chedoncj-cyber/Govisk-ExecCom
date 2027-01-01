"""
GovRisk Corpus Processor
Regulatory-aware text chunker and metadata extractor.
Takes raw scraped content and produces clean CorpusChunks ready for embedding.
"""

import re
from dataclasses import dataclass
from typing import Iterator

from tools.corpus.scraper_base import CorpusChunk

# ---------------------------------------------------------------------------
# Rule boundary detection
# ---------------------------------------------------------------------------

# Patterns that indicate a new rule/section starts
RULE_BOUNDARY_PATTERNS = [
    re.compile(r"^(CASS|SUP|SYSC|DEPP|PRIN)\s+\d+[\.\d]+[RGA]?\s", re.MULTILINE),
    re.compile(r"^(Article|Section|Rule|Regulation)\s+\d+", re.MULTILINE | re.IGNORECASE),
    re.compile(r"^\d+\.\d+[\.\d]*\s+[A-Z]", re.MULTILINE),
    re.compile(r"^[IVX]+\.\s+[A-Z]", re.MULTILINE),
]

METADATA_PATTERNS = {
    "effective_date": re.compile(
        r"(?:effective|in force|comes into effect|applicable from)[:\s]+(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}|\w+ \d{4})",
        re.IGNORECASE,
    ),
    "last_amended": re.compile(
        r"(?:last amended|updated|revised)[:\s]+(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}|\w+ \d{4})",
        re.IGNORECASE,
    ),
    "rule_ref_inline": re.compile(
        r"(CASS|SUP|SYSC|DEPP|PRIN|CONC)\s+\d+[\.\d]*[RGA]?",
    ),
    "penalty_amount": re.compile(
        r"£([\d,]+(?:\.\d+)?)\s*(?:million|m\b)?",
        re.IGNORECASE,
    ),
}

# Severity signals
HIGH_SIGNALS = frozenset(["must", "breach", "failure", "penalty", "fine", "censure",
                           "prohibited", "unauthorised", "critical", "mandatory"])
MEDIUM_SIGNALS = frozenset(["should", "review", "monitor", "guidance", "consider",
                             "expect", "best practice", "where appropriate"])


def process_raw_text(
    text: str,
    source: str,
    regulator: str,
    sourcebook: str,
    jurisdiction: str,
    region: str,
    url: str,
    tags: str,
    category: str,
    max_chunk_chars: int = 900,
    overlap_chars: int = 100,
) -> list[CorpusChunk]:
    """
    Turn raw scraped text into a list of CorpusChunks.
    Uses regulatory boundary detection for splits, falls back to character chunking.
    """
    if not text or len(text.strip()) < 50:
        return []

    text = _normalise(text)
    sections = _split_at_rule_boundaries(text, max_chunk_chars)
    if len(sections) <= 1:
        sections = _character_chunk(text, max_chunk_chars, overlap_chars)

    chunks: list[CorpusChunk] = []
    for section in sections:
        if len(section.strip()) < 60:
            continue
        meta = _extract_metadata(section)
        chunks.append(CorpusChunk(
            source=source,
            regulator=regulator,
            sourcebook=sourcebook,
            rule_ref=meta.get("rule_ref", ""),
            rule_type=_infer_rule_type(section, sourcebook),
            jurisdiction=jurisdiction,
            region=region,
            effective_date=meta.get("effective_date", ""),
            last_amended=meta.get("last_amended", ""),
            text=section,
            title=_extract_title(section),
            url=url,
            tags=tags,
            category=category,
            severity_signal=_score_severity(section),
        ))

    return chunks


def _normalise(text: str) -> str:
    text = re.sub(r"\r\n|\r", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def _split_at_rule_boundaries(text: str, max_chars: int) -> list[str]:
    """Split on regulatory rule references (CASS 7.13.4R etc.)."""
    for pattern in RULE_BOUNDARY_PATTERNS:
        positions = [m.start() for m in pattern.finditer(text)]
        if len(positions) >= 2:
            sections = []
            for i, pos in enumerate(positions):
                end = positions[i + 1] if i + 1 < len(positions) else len(text)
                section = text[pos:end].strip()
                if len(section) > max_chars:
                    # sub-chunk long sections
                    sections.extend(_character_chunk(section, max_chars, 80))
                else:
                    sections.append(section)
            return sections
    return [text]


def _character_chunk(text: str, max_chars: int, overlap: int) -> list[str]:
    """Sentence-aware character chunking with overlap."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks: list[str] = []
    current = ""
    for s in sentences:
        if len(current) + len(s) + 1 <= max_chars:
            current = (current + " " + s).strip()
        else:
            if current:
                chunks.append(current)
            # Start next chunk with overlap from previous
            if overlap and current:
                words = current.split()
                overlap_text = " ".join(words[-max(1, overlap // 6):])
                current = (overlap_text + " " + s).strip()
            else:
                current = s[:max_chars]
    if current:
        chunks.append(current)
    return chunks or [text[:max_chars]]


def _extract_metadata(text: str) -> dict:
    meta = {}
    for key, pattern in METADATA_PATTERNS.items():
        m = pattern.search(text)
        if m:
            if key == "rule_ref_inline":
                meta["rule_ref"] = m.group(0)
            elif key == "penalty_amount":
                pass  # don't add to metadata dict
            else:
                meta[key] = m.group(1)
    return meta


def _extract_title(text: str) -> str:
    """Use the first meaningful line as a title (max 100 chars)."""
    for line in text.split("\n"):
        line = line.strip()
        if len(line) >= 10:
            return line[:100]
    return text[:80]


def _score_severity(text: str) -> str:
    text_l = text.lower()
    words = set(re.findall(r"\b\w+\b", text_l))
    if words & HIGH_SIGNALS:
        return "HIGH"
    if words & MEDIUM_SIGNALS:
        return "MEDIUM"
    return "LOW"


def _infer_rule_type(text: str, sourcebook: str) -> str:
    if "CASS" in sourcebook:
        return "CASS Rule"
    if "enforcement" in sourcebook.lower() or "breach" in text.lower()[:200]:
        return "Enforcement"
    if "guidance" in text.lower()[:200]:
        return "Guidance"
    if "SYSC" in sourcebook or "governance" in sourcebook.lower():
        return "Governance Rule"
    return "Regulatory Rule"
