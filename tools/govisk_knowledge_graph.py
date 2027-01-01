"""
GovRisk Knowledge Graph
NetworkX-based regulatory knowledge graph.
Nodes: Rule, Regulator, Enforcement, Firm, Concept, Jurisdiction
Edges: enforced_by, implements, related_to, amended_by, applies_to

The graph serialises to/from JSON so it persists without a database.
"""

import json
import re
from pathlib import Path
from typing import Literal

try:
    import networkx as nx
    _NX = True
except ImportError:
    _NX = False

BASE_DIR = Path(__file__).parent.parent
GRAPH_PATH = BASE_DIR / ".corpus" / "knowledge_graph.json"

NodeType = Literal["Rule", "Regulator", "Enforcement", "Firm", "Concept", "Jurisdiction"]
EdgeType = Literal["enforced_by", "implements", "related_to", "amended_by", "applies_to"]


def _require_nx():
    if not _NX:
        raise RuntimeError("networkx not installed — run: pip install networkx")


# ---------------------------------------------------------------------------
# Graph build helpers
# ---------------------------------------------------------------------------

def build_graph_from_chunks(chunks: list[dict]) -> "nx.DiGraph":
    """
    Seed the knowledge graph from corpus chunks.
    Each chunk contributes: Rule node, Regulator node, Jurisdiction node, edges.
    """
    _require_nx()
    G: nx.DiGraph = nx.DiGraph()

    for c in chunks:
        rule_id = c.get("rule_ref") or c.get("id")
        if not rule_id:
            continue

        # Rule node
        G.add_node(rule_id, type="Rule", **{
            "title": c.get("title", ""),
            "jurisdiction": c.get("jurisdiction", ""),
            "region": c.get("region", ""),
            "category": c.get("category", ""),
            "effective_date": c.get("effective_date", ""),
            "severity": _infer_severity(c.get("text", "")),
            "source": c.get("source", ""),
        })

        # Regulator node
        regulator = c.get("regulator", "")
        if regulator:
            G.add_node(regulator, type="Regulator", jurisdiction=c.get("jurisdiction", ""))
            G.add_edge(rule_id, regulator, rel="enforced_by")

        # Jurisdiction node
        jurisdiction = c.get("jurisdiction", "")
        if jurisdiction:
            G.add_node(jurisdiction, type="Jurisdiction", region=c.get("region", ""))
            G.add_edge(rule_id, jurisdiction, rel="applies_to")

        # Concept nodes from tags
        for tag in (c.get("tags") or "").split(","):
            tag = tag.strip()
            if tag:
                G.add_node(tag, type="Concept")
                G.add_edge(rule_id, tag, rel="related_to")

        # Amendment edges
        amended = c.get("last_amended")
        if amended:
            G.nodes[rule_id]["last_amended"] = amended

    return G


def add_enforcement_action(
    G: "nx.DiGraph",
    action_id: str,
    firm: str,
    regulator: str,
    rule_refs: list[str],
    amount_gbp: float = 0.0,
    date: str = "",
) -> None:
    """Add an enforcement action to the graph."""
    _require_nx()
    G.add_node(action_id, type="Enforcement", firm=firm, regulator=regulator,
               amount_gbp=amount_gbp, date=date)
    G.add_node(firm, type="Firm")
    G.add_edge(action_id, firm, rel="applies_to")
    G.add_edge(action_id, regulator, rel="enforced_by")
    for r in rule_refs:
        if r in G:
            G.add_edge(action_id, r, rel="implements")


# ---------------------------------------------------------------------------
# Risk scoring
# ---------------------------------------------------------------------------

SEVERITY_WEIGHTS = {
    "Rule": {"HIGH": 10, "MEDIUM": 5, "LOW": 2},
    "Enforcement": {"HIGH": 20, "MEDIUM": 10, "LOW": 5},
}

BREACH_SIGNALS = [
    "breach", "failure", "failure to", "fine", "penalty", "censure",
    "critical", "must", "MUST", "CASS 7", "CASS 6", "segregation failure",
]

CAUTION_SIGNALS = [
    "review", "monitor", "guidance", "consider", "where appropriate",
    "should", "best practice",
]


def _infer_severity(text: str) -> str:
    text_l = text.lower()
    if any(s in text_l for s in BREACH_SIGNALS):
        return "HIGH"
    if any(s in text_l for s in CAUTION_SIGNALS):
        return "MEDIUM"
    return "LOW"


def compute_risk_score(
    G: "nx.DiGraph",
    jurisdiction: str | None = None,
    region: str | None = None,
    category: str | None = None,
) -> dict:
    """
    Compute a GovRisk Risk Score for a given jurisdiction/region/category slice.
    Returns: {score: float(0-100), breakdown: dict, top_rules: list}
    """
    _require_nx()
    total = 0.0
    max_possible = 0.0
    rule_scores: list[tuple[float, str, str]] = []  # (score, id, title)

    for node, data in G.nodes(data=True):
        ntype = data.get("type")
        if ntype not in SEVERITY_WEIGHTS:
            continue
        if jurisdiction and data.get("jurisdiction") != jurisdiction:
            continue
        if region and data.get("region") != region:
            continue
        if category and category.lower() not in data.get("category", "").lower():
            continue

        severity = data.get("severity", "LOW")
        weight = SEVERITY_WEIGHTS[ntype].get(severity, 0)

        # Degree amplifier — well-connected rules are more critical
        degree = G.degree(node)
        amp = 1 + min(degree * 0.1, 1.0)

        score = weight * amp
        total += score
        max_possible += SEVERITY_WEIGHTS[ntype]["HIGH"] * 2
        if ntype == "Rule":
            rule_scores.append((score, node, data.get("title", "")))

    normalised = round(min(total / max(max_possible, 1) * 100, 100), 1) if max_possible else 0.0
    rule_scores.sort(reverse=True)

    return {
        "score": normalised,
        "risk_band": _band(normalised),
        "total_rules_scored": len(rule_scores),
        "top_rules": [{"id": r[1], "title": r[2], "score": round(r[0], 1)} for r in rule_scores[:5]],
    }


def _band(score: float) -> str:
    if score >= 70:
        return "CRITICAL"
    if score >= 45:
        return "HIGH"
    if score >= 20:
        return "MEDIUM"
    return "LOW"


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def save_graph(G: "nx.DiGraph", path: Path = GRAPH_PATH) -> None:
    _require_nx()
    path.parent.mkdir(exist_ok=True)
    data = nx.node_link_data(G)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def load_graph(path: Path = GRAPH_PATH) -> "nx.DiGraph":
    _require_nx()
    if not path.exists():
        return nx.DiGraph()
    data = json.loads(path.read_text(encoding="utf-8"))
    return nx.node_link_graph(data, directed=True)


def graph_summary(G: "nx.DiGraph") -> dict:
    _require_nx()
    type_counts: dict[str, int] = {}
    for _, d in G.nodes(data=True):
        t = d.get("type", "Unknown")
        type_counts[t] = type_counts.get(t, 0) + 1
    return {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "by_type": type_counts,
    }
