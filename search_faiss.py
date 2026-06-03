# search_faiss.py
import os
import  faiss
import numpy as np
import pandas as pd
import json
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env and API key
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment (.env).")

genai.configure(api_key=API_KEY)

# Paths (adjust if your filenames differ)
FAISS_INDEX_PATH = "faiss.index"
IDS_CSV = "faiss_ids.csv"               # created by build_faiss.py
CHUNKS_JSONL = os.path.join("chunks", "catalog_chunks.jsonl")

# number of top results to return
TOP_K = 5

def load_chunks_from_jsonl(jsonl_path):
    """Return list of chunk texts in the same order as file lines."""
    texts = []
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            # expecting each line as {"text": "..."} or similar
            # adjust key if you used a different field
            text = obj.get("text") or obj.get("content") or obj.get("chunk") or ""
            texts.append(text)
    return texts

def get_query_embedding(text):
    """Call Gemini embedding model and return a numpy float32 vector."""
    # model name used earlier in your scripts: "models/text-embedding-004"
    model = "models/text-embedding-004"
    resp = genai.embed_content(model=model, content=text)
    # resp can be dict-like with key "embedding"
    emb = resp.get("embedding") if isinstance(resp, dict) else resp["embedding"]
    # emb may be a list of floats
    vec = np.array(emb, dtype="float32")
    return vec

def main():
    # load FAISS index
    if not os.path.exists(FAISS_INDEX_PATH):
        raise FileNotFoundError(f"{FAISS_INDEX_PATH} not found. Build it first with build_faiss.py")

    index = faiss.read_index(FAISS_INDEX_PATH)

    # load ID mapping or fallback to reading chunks directly
    if os.path.exists(IDS_CSV):
        ids_df = pd.read_csv(IDS_CSV)
        ids = ids_df["id"].astype(str).tolist()
    else:
        # fallback: use numeric ids 0..N-1
        ids = None

    # load text chunks (this returns list where index i => chunk_i text)
    chunks = load_chunks_from_jsonl(CHUNKS_JSONL)
    if len(chunks) == 0:
        raise RuntimeError("No chunks found in chunks/catalog_chunks.jsonl — make sure your chunks file is present.")

    print(f"Loaded {len(chunks)} chunks, index ntotal = {index.ntotal}")

    while True:
        query = input("\nEnter question (or 'exit' to quit): ").strip()
        if not query:
            continue
        if query.lower() in ("exit", "quit"):
            print("Goodbye.")
            break

        # create embedding for query
        qvec = get_query_embedding(query).reshape(1, -1).astype("float32")

        # search FAISS
        distances, indices = index.search(qvec, TOP_K)
        indices = indices[0].tolist()
        distances = distances[0].tolist()

        # print top-k chunks
        print("\nTop results:")
        for rank, (idx, dist) in enumerate(zip(indices, distances), start=1):
            if idx < 0 or idx >= len(chunks):
                continue
            chunk_text = chunks[idx]
            print(f"\n[{rank}] idx={idx}  dist={dist:.4f}\n{chunk_text[:500]}")  # show first 500 chars

        # OPTIONAL: produce an aggregated answer using Gemini (RAG style)
        do_answer = input("\nGenerate final answer using Gemini? (y/N): ").strip().lower()
        if do_answer == "y":
            # build context string (concatenate top chunks)
            context = "\n\n---\n\n".join(chunks[i] for i in indices if 0 <= i < len(chunks))
            prompt = (
                "You are an assistant. Use the following extracted context from documents to answer the question.\n\n"
                "CONTEXT:\n" + context + "\n\nQUESTION:\n" + query + "\n\nAnswer concisely, and if the answer is not in the context, say 'I don't know from the provided context.'"
            )

            # Use a Gemini chat/generation model (adjust model name if needed)
            gen = genai.generate(model="models/text-bison-001",  # or other available model
                                 prompt=prompt,
                                 max_output_tokens=512)

            # gen may be dict-like; try to extract text
            if isinstance(gen, dict):
                out_text = gen.get("candidates", [{}])[0].get("content", "")
            else:
                # fallback if library returns a different structure
                out_text = str(gen)

            print("\n=== GENERATED ANSWER ===\n")
            print(out_text.strip())
            print("\n=== end ===\n")

if __name__ == "__main__":
    main()
