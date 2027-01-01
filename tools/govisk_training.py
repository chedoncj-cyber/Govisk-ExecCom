"""
GovRisk Training Data Generator
Generates synthetic Q&A pairs from regulatory corpus chunks for fine-tuning.
Uses GPT-4 to generate Q&A, then fine-tunes a sentence-transformer on (query, passage) pairs.
"""

import json
import os
import random
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

try:
    from openai import OpenAI as _OpenAI
    _OPENAI = True
except ImportError:
    _OPENAI = False

try:
    from sentence_transformers import SentenceTransformer, InputExample
    from sentence_transformers.losses import MultipleNegativesRankingLoss
    from torch.utils.data import DataLoader
    _ST = True
except ImportError:
    _ST = False

BASE_DIR = Path(__file__).parent.parent
TRAINING_DIR = BASE_DIR / ".corpus" / "training"
TRAINING_DIR.mkdir(parents=True, exist_ok=True)

QA_PAIRS_PATH = TRAINING_DIR / "qa_pairs.jsonl"
FINETUNED_MODEL_PATH = TRAINING_DIR / "govisk-embedder"


# ---------------------------------------------------------------------------
# Q&A Pair Generation
# ---------------------------------------------------------------------------

QA_SYSTEM_PROMPT = """You are a regulatory compliance expert generating training data.
Given a regulatory text passage, produce {n} realistic question-answer pairs that a
compliance professional might ask and that the passage answers.

Output ONLY a JSON array of objects with keys "question" and "answer".
No markdown, no explanation.

Example format:
[
  {"question": "What are the CASS 7 segregation requirements?",
   "answer": "Under CASS 7.13.4R, firms must segregate client money..."}
]"""


def generate_qa_pairs(
    chunks: list[dict],
    n_per_chunk: int = 3,
    max_chunks: int = 500,
    batch_size: int = 10,
) -> list[dict]:
    """
    Generate synthetic Q&A pairs from corpus chunks using GPT-4.
    Returns list of {question, answer, rule_ref, jurisdiction, chunk_id}.
    Saves progressively to QA_PAIRS_PATH.
    """
    if not _OPENAI:
        raise RuntimeError("openai package required — pip install openai")

    client = _OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    pairs: list[dict] = []

    # Load existing progress
    existing_ids: set[str] = set()
    if QA_PAIRS_PATH.exists():
        for line in QA_PAIRS_PATH.read_text().splitlines():
            try:
                p = json.loads(line)
                existing_ids.add(p.get("chunk_id", ""))
                pairs.append(p)
            except Exception:
                pass

    sample = [c for c in chunks if c.get("id") not in existing_ids]
    random.shuffle(sample)
    sample = sample[:max_chunks]

    print(f"Generating Q&A for {len(sample)} chunks ({n_per_chunk} pairs each)...")

    with QA_PAIRS_PATH.open("a", encoding="utf-8") as f:
        for i, chunk in enumerate(sample):
            text = chunk.get("text", "")
            if len(text) < 80:
                continue

            try:
                resp = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": QA_SYSTEM_PROMPT.format(n=n_per_chunk)},
                        {"role": "user", "content": f"Regulatory text:\n{text[:1500]}"},
                    ],
                    temperature=0.7,
                    max_tokens=800,
                )
                raw = resp.choices[0].message.content.strip()
                # Strip markdown fences if present
                raw = raw.strip("```json").strip("```").strip()
                qa_list = json.loads(raw)
            except Exception as e:
                print(f"  Chunk {i}: error — {e}")
                time.sleep(1)
                continue

            for qa in qa_list[:n_per_chunk]:
                pair = {
                    "question": qa.get("question", ""),
                    "answer": qa.get("answer", ""),
                    "passage": text[:900],
                    "rule_ref": chunk.get("rule_ref", ""),
                    "jurisdiction": chunk.get("jurisdiction", ""),
                    "category": chunk.get("category", ""),
                    "chunk_id": chunk.get("id", ""),
                }
                if pair["question"] and pair["answer"]:
                    pairs.append(pair)
                    f.write(json.dumps(pair, ensure_ascii=False) + "\n")

            if i % 50 == 0:
                print(f"  Progress: {i}/{len(sample)} chunks, {len(pairs)} pairs")
            time.sleep(0.5)

    print(f"Done. Total Q&A pairs: {len(pairs)}")
    return pairs


# ---------------------------------------------------------------------------
# Sentence Transformer Fine-tuning
# ---------------------------------------------------------------------------

def finetune_embedder(
    qa_pairs_path: Path = QA_PAIRS_PATH,
    base_model: str = "all-MiniLM-L6-v2",
    output_path: Path = FINETUNED_MODEL_PATH,
    epochs: int = 3,
    batch_size: int = 32,
    warmup_steps: int = 100,
) -> str:
    """
    Fine-tune a sentence-transformer on (question, passage) pairs using
    Multiple Negatives Ranking Loss — the standard for retrieval fine-tuning.
    Returns the path to the saved model.
    """
    if not _ST:
        raise RuntimeError("sentence-transformers and torch required — pip install sentence-transformers torch")

    if not qa_pairs_path.exists():
        raise FileNotFoundError(f"Q&A pairs file not found: {qa_pairs_path}")

    pairs: list[dict] = []
    for line in qa_pairs_path.read_text().splitlines():
        try:
            pairs.append(json.loads(line))
        except Exception:
            pass

    if not pairs:
        raise ValueError("No Q&A pairs found")

    print(f"Fine-tuning {base_model} on {len(pairs)} pairs...")

    model = SentenceTransformer(base_model)
    examples = [
        InputExample(texts=[p["question"], p["passage"]])
        for p in pairs
        if p.get("question") and p.get("passage")
    ]

    loader = DataLoader(examples, shuffle=True, batch_size=batch_size)
    loss = MultipleNegativesRankingLoss(model)

    model.fit(
        train_objectives=[(loader, loss)],
        epochs=epochs,
        warmup_steps=warmup_steps,
        output_path=str(output_path),
        show_progress_bar=True,
    )

    print(f"Model saved to: {output_path}")
    return str(output_path)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import argparse
    from tools.corpus.scraper_base import load_corpus_chunks

    parser = argparse.ArgumentParser(description="GovRisk Training Data Generator")
    parser.add_argument("--mode", choices=["generate", "finetune", "both"], default="both")
    parser.add_argument("--max-chunks", type=int, default=500)
    parser.add_argument("--n-per-chunk", type=int, default=3)
    parser.add_argument("--epochs", type=int, default=3)
    args = parser.parse_args()

    if args.mode in ("generate", "both"):
        chunks = [c.to_dict() for c in load_corpus_chunks()]
        generate_qa_pairs(chunks, n_per_chunk=args.n_per_chunk, max_chunks=args.max_chunks)

    if args.mode in ("finetune", "both"):
        finetune_embedder(epochs=args.epochs)
