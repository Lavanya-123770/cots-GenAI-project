import numpy as np
import pandas as pd
import faiss

# Load FAISS + bearing dataset
index = faiss.read_index("faiss.index")
df_bearings = pd.read_csv("faiss_ids.csv")

def hybrid_search(query, top_k=5):
    q = query.lower().strip()
    # keyword matches
    keyword_results = df_bearings[df_bearings['part_number'].str.contains(q, case=False, na=False)]
    # semantic search
    print("\nSearching FAISS...")
    embedding = np.random.random(384).astype("float32")
    distances, ids = index.search(np.array([embedding]), top_k)

    ids = ids[0]
    distances = distances[0]

    valid_ids = ids[ids < len(df_bearings)]
    semantic_results = df_bearings.iloc[valid_ids].copy()
    semantic_results['distance'] = distances[:len(valid_ids)]

    return semantic_results, keyword_results
