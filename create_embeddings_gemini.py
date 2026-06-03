import os
import json
import numpy as np
import google.generativeai as genai

# Load API key
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

CHUNK_FILE = "chunks/all_chunks.jsonl"
OUT_DIR = "embeddings"
MODEL = "models/text-embedding-004"

os.makedirs(OUT_DIR, exist_ok=True)

def embed_text(text):
    result = genai.embed_content(
        model=MODEL,
        content=text
    )
    return result["embedding"]

def main():
    print("Using key:", api_key[:10] + "****************")
    print("Creating embeddings...")

    with open(CHUNK_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    for i, line in enumerate(lines):
        obj = json.loads(line)
        chunk_text = obj["text"]

        emb = embed_text(chunk_text)

        path = os.path.join(OUT_DIR, f"{i}.npy")
        np.save(path, np.array(emb))

        print(f"Saved embedding {i} → embeddings/{i}.npy")

    print("All embeddings created successfully!")

if __name__ == "__main__":
    main()
