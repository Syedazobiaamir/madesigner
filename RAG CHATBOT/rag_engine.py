"""
RAG Engine — retrieval + Claude generation.
Loaded once by app.py via @st.cache_resource.
"""

import json
import numpy as np
from pathlib import Path

import anthropic
import faiss
from sentence_transformers import SentenceTransformer

INDEX_FILE  = Path("index/faiss.index")
CHUNKS_FILE = Path("index/chunks.json")
MODEL_NAME  = "all-MiniLM-L6-v2"
CLAUDE_MODEL = "claude-sonnet-4-6"
TOP_K = 4
RELEVANCE_THRESHOLD = 0.30   # min cosine score to consider a chunk relevant

SYSTEM_PROMPT = """You are a knowledgeable assistant for an advertising agency.
You have access to three internal documents:
- Nike Brand Guidelines
- Oatly Case Study
- Patagonia Case Study

You must ONLY answer questions using information from these documents.
Never use outside knowledge. Never speculate. Never invent citations.

When you answer, use this exact format:

ANSWER:
[Your direct answer based solely on the documents]

SOURCE:
[The document name the answer comes from]

QUOTE:
[The most relevant verbatim sentence or two from the documents that supports your answer]

If the provided document excerpts do not contain enough information to answer the question,
respond ONLY with:

ANSWER:
I can only answer questions based on the three provided documents (Nike Brand Guidelines, Oatly Case Study, Patagonia Case Study). This topic is not covered in those documents.

SOURCE:
N/A

QUOTE:
N/A"""


class RAGEngine:
    def __init__(self):
        if not INDEX_FILE.exists() or not CHUNKS_FILE.exists():
            raise FileNotFoundError(
                "Index not found. Run build_index.py first."
            )
        self.embed_model = SentenceTransformer(MODEL_NAME)
        self.faiss_index = faiss.read_index(str(INDEX_FILE))
        with open(CHUNKS_FILE, encoding="utf-8") as f:
            self.chunks = json.load(f)
        self.client = anthropic.Anthropic()

    # ─────────────────────────────────────────
    # Retrieval
    # ─────────────────────────────────────────
    def retrieve(self, query: str, k: int = TOP_K) -> list[dict]:
        vec = self.embed_model.encode([query], normalize_embeddings=True)
        scores, ids = self.faiss_index.search(
            np.array(vec, dtype=np.float32), k
        )
        results = []
        for score, idx in zip(scores[0], ids[0]):
            if idx == -1:
                continue
            chunk = self.chunks[idx].copy()
            chunk["score"] = float(score)
            results.append(chunk)
        return results

    # ─────────────────────────────────────────
    # Generation
    # ─────────────────────────────────────────
    def _parse_response(self, text: str) -> dict:
        """Parse ANSWER / SOURCE / QUOTE blocks from Claude's response."""
        def extract(label: str) -> str:
            marker = f"{label}:"
            if marker not in text:
                return ""
            after = text.split(marker, 1)[1]
            # Take content until next block marker or end
            for next_label in ["ANSWER:", "SOURCE:", "QUOTE:"]:
                if next_label != marker and next_label in after:
                    after = after.split(next_label, 1)[0]
            return after.strip()

        return {
            "answer": extract("ANSWER"),
            "source": extract("SOURCE"),
            "quote":  extract("QUOTE"),
        }

    def ask(self, query: str, threshold: float = RELEVANCE_THRESHOLD) -> dict:
        """Full RAG pipeline: retrieve → filter → generate."""
        retrieved = self.retrieve(query)
        top_score = retrieved[0]["score"] if retrieved else 0.0

        # Pre-filter: if nothing is relevant enough, skip Claude entirely
        if top_score < threshold:
            return {
                "answer": (
                    "I can only answer questions based on the three provided documents "
                    "(Nike Brand Guidelines, Oatly Case Study, Patagonia Case Study). "
                    "This topic is not covered in those documents."
                ),
                "source": "N/A",
                "quote":  "N/A",
                "refused": True,
                "top_score": top_score,
                "chunks": [],
            }

        # Build context block
        context = ""
        for i, chunk in enumerate(retrieved):
            context += (
                f"[EXCERPT {i+1} — Source: {chunk['doc_name']}, Page {chunk['page']}]\n"
                f"{chunk['text']}\n\n"
            )

        response = self.client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{
                "role": "user",
                "content": f"Question: {query}\n\nDocument Excerpts:\n{context}"
            }],
        )

        raw = response.content[0].text
        parsed = self._parse_response(raw)
        refused = parsed["source"].strip().upper() == "N/A"

        return {
            "answer":    parsed["answer"],
            "source":    parsed["source"],
            "quote":     parsed["quote"],
            "refused":   refused,
            "top_score": top_score,
            "chunks":    retrieved,
        }
