# File: search_faiss_fixed.py
# Final corrected script (uses models/gemini-flash-latest for generation)
import os
import faiss
import numpy as np
import pandas as pd
import json
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env and API key
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# configure client
genai.configure(api_key=API_KEY)

# Files
FAISS_INDEX_PATH = "faiss.index"
CHUNKS_JSONL = os.path.join("chunks", "catalog_chunks.jsonl")
TOP_K = 5


def load_chunks(jsonl_path):
    chunks = []
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            text = obj.get("text") or obj.get("content") or obj.get("chunk") or ""
            chunks.append(text)
    return chunks


def get_query_embedding(text):
    resp = genai.embed_content(
        model="models/text-embedding-004",
        content=text
    )

    # Support common response shapes
    if isinstance(resp, dict):
        if "embedding" in resp:
            emb = resp["embedding"]
        elif "embeddings" in resp and len(resp["embeddings"]) > 0:
            first = resp["embeddings"][0]
            if isinstance(first, dict) and "embedding" in first:
                emb = first["embedding"]
            else:
                emb = first
        else:
            raise RuntimeError("Unexpected embedding response shape: " + str(resp))
    else:
        emb = getattr(resp, "embedding", None) or getattr(resp, "embeddings", None)
        if hasattr(emb, "embedding"):
            emb = emb.embedding

    return np.array(emb, dtype="float32")


def main():
    if not os.path.exists(FAISS_INDEX_PATH):
        raise FileNotFoundError("faiss.index not found — run build_faiss.py first")

    index = faiss.read_index(FAISS_INDEX_PATH)
    chunks = load_chunks(CHUNKS_JSONL)
    if len(chunks) == 0:
        raise RuntimeError("No chunks found in " + CHUNKS_JSONL)

    print(f"Loaded {len(chunks)} chunks, index ntotal = {index.ntotal}")

    while True:
        query = input("\nEnter question (or exit): ").strip()
        if not query:
            continue
        if query.lower() == "exit":
            print("Goodbye.")
            break

        try:
            qvec = get_query_embedding(query).reshape(1, -1)
        except Exception as e:
            print("Error creating query embedding:", e)
            continue

        try:
            distances, indices = index.search(qvec, TOP_K)
        except Exception as e:
            print("FAISS search error:", e)
            continue

        indices = indices[0].tolist()
        distances = distances[0].tolist()

        print("\nTop results:")
        for rank, (idx, dist) in enumerate(zip(indices, distances), start=1):
            if idx < 0 or idx >= len(chunks):
                continue
            print(f"\n[{rank}] idx={idx}  dist={dist:.4f}\n{chunks[idx][:500]}")

        use_gemini = input("\nGenerate final answer using Gemini? (y/N): ").strip().lower()
        if use_gemini == "y":
            # Build context and prompt
            context = "\n\n---\n\n".join(chunks[i] for i in indices if 0 <= i < len(chunks))
            prompt = f"""
You are an assistant. Use the following context to answer the question.

CONTEXT:
{context}

QUESTION:
{query}

If the answer is not in the context, reply: "I don't know from the provided context."
"""

            try:
                # Use a model that your key supports (from your model list)
                model = genai.GenerativeModel("models/gemini-flash-latest")
                response = model.generate_content(prompt)

                out_text = getattr(response, "text", None)
                if out_text is None:
                    if isinstance(response, dict):
                        out_text = response.get("candidates", [{}])[0].get("content", "")
                    else:
                        out_text = str(response)

                print("\n=== GENERATED ANSWER ===\n")
                print(out_text.strip())
                print("\n=== end ===\n")

            except Exception as e:
                print("Error during generation:", e)
                print("You can skip generation (press N) to avoid cloud calls.")


if __name__ == "__main__":
    main()
