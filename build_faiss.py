import os
import numpy as np
import  faiss
import pandas as pd

EMB_DIR = "embeddings"
CHUNK_DIR = "chunks"

def load_embeddings():
    vectors = []
    ids = []

    for fname in os.listdir(EMB_DIR):
        if fname.endswith(".npy"):
            path = os.path.join(EMB_DIR, fname)
            vec = np.load(path)
            vectors.append(vec)
            ids.append(fname.replace(".npy", ""))
    
    return np.array(vectors).astype("float32"), ids


def build_faiss_index():
    vectors, ids = load_embeddings()
    print("Loaded vectors:", vectors.shape)

    dim = vectors.shape[1]

    index = faiss.IndexFlatL2(dim)
    index.add(vectors)

    faiss.write_index(index, "faiss.index")

    pd.DataFrame({"id": ids}).to_csv("faiss_ids.csv", index=False)

    print("FAISS index saved as faiss.index")
    print("ID mapping saved to faiss_ids.csv")


if __name__ == "__main__":
    build_faiss_index()
