import faiss
import numpy as np
import pandas as pd
import google.generativeai as genai
import os

EMB_DIR = "embeddings"

from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=api_key)

def embed_query(text):
    result = genai.embed_content(
        model="models/text-embedding-004",
        content=text
    )
    return np.array(result["embedding"], dtype="float32")

def search_faiss(query, k=5):
    index = faiss.read_index("faiss.index")
    ids_df = pd.read_csv("faiss_ids.csv")

    q_vec = embed_query(query).reshape(1, -1)
    distances, indices = index.search(q_vec, k)

    chunk_ids = [ids_df.iloc[i]["id"] for i in indices[0]]
    return chunk_ids

if __name__ == "__main__":
    user_query = input("Ask anything: ")
    result = search_faiss(user_query)
    print("Top results:\n", result)
