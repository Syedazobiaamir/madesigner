"""
Chunks the 3 PDFs, embeds them with sentence-transformers, and saves a FAISS index.
Run once before launching app.py.
"""

import json
import numpy as np
from pathlib import Path

import faiss
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

DOCS_DIR   = Path("docs")
INDEX_DIR  = Path("index")
INDEX_FILE = INDEX_DIR / "faiss.index"
CHUNKS_FILE = INDEX_DIR / "chunks.json"
MODEL_NAME = "all-MiniLM-L6-v2"
MIN_CHUNK_LEN = 60   # discard very short fragments

INDEX_DIR.mkdir(exist_ok=True)

# ─────────────────────────────────────────────
# Step 1: Extract and chunk text from PDFs
# ─────────────────────────────────────────────
def extract_chunks(pdf_path: Path) -> list[dict]:
    reader = PdfReader(str(pdf_path))
    doc_name = pdf_path.stem.replace("_", " ").title()

    # Collect full text per page
    pages_text = []
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages_text.append((page_num, text))

    chunks = []
    for page_num, text in pages_text:
        # Split on single newline — each line is a sentence fragment or heading
        lines = [l.strip() for l in text.split("\n") if l.strip()]

        # Group lines into chunks: a new chunk starts when a short line
        # (likely a section heading) is followed by longer lines
        current_lines = []
        for line in lines:
            is_heading = len(line) < 60 and not line.endswith(",")
            if is_heading and current_lines:
                # Save current chunk before starting new one
                combined = " ".join(current_lines)
                if len(combined) >= MIN_CHUNK_LEN:
                    chunks.append({
                        "doc_name": doc_name,
                        "filename": pdf_path.name,
                        "page": page_num,
                        "text": combined,
                    })
                current_lines = [line]
            else:
                current_lines.append(line)

        # Save last chunk on this page
        if current_lines:
            combined = " ".join(current_lines)
            if len(combined) >= MIN_CHUNK_LEN:
                chunks.append({
                    "doc_name": doc_name,
                    "filename": pdf_path.name,
                    "page": page_num,
                    "text": combined,
                })

    return chunks


def build_chunks() -> list[dict]:
    pdf_files = sorted(DOCS_DIR.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"No PDFs found in '{DOCS_DIR}'. Run create_docs.py first.")

    all_chunks = []
    for pdf in pdf_files:
        chunks = extract_chunks(pdf)
        print(f"  {pdf.name}: {len(chunks)} chunk(s)")
        all_chunks.extend(chunks)

    print(f"\nTotal chunks: {len(all_chunks)}")
    return all_chunks


# ─────────────────────────────────────────────
# Step 2: Embed with sentence-transformers
# ─────────────────────────────────────────────
def embed_chunks(chunks: list[dict]) -> np.ndarray:
    print(f"\nLoading embedding model '{MODEL_NAME}' ...")
    model = SentenceTransformer(MODEL_NAME)
    texts = [c["text"] for c in chunks]
    print(f"Embedding {len(texts)} chunk(s) ...")
    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,   # cosine sim = dot product
    )
    return np.array(embeddings, dtype=np.float32)


# ─────────────────────────────────────────────
# Step 3: Build and save FAISS index
# ─────────────────────────────────────────────
def build_faiss(embeddings: np.ndarray) -> faiss.Index:
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)   # inner product on normalized vecs = cosine sim
    index.add(embeddings)
    return index


if __name__ == "__main__":
    print("=== Building RAG Index ===\n")

    print("Extracting chunks from PDFs ...")
    chunks = build_chunks()

    embeddings = embed_chunks(chunks)

    print("\nBuilding FAISS index ...")
    index = build_faiss(embeddings)
    faiss.write_index(index, str(INDEX_FILE))

    with open(CHUNKS_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print(f"\nIndex saved  : {INDEX_FILE}")
    print(f"Chunks saved : {CHUNKS_FILE} ({len(chunks)} entries)")
    print("\nDone. Run: streamlit run app.py")
