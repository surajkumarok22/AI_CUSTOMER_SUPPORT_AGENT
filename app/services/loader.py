import os
from itertools import islice
import numpy as np
from sentence_transformers import SentenceTransformer

def load_chunking():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "..", "..", "data", "raw_docs", "faq.txt")
    file_path = os.path.abspath(file_path)
    # print(file_path)
    
    with open(file_path, "r", encoding="utf-8") as f:
        text_data = f.read()
    words = text_data.split("Q:")
    chunks = []

    for word in words:

        if not word.strip():
            continue

        chunk_text = word.strip()
        source = chunk_text.split("\n")[0].strip()
        chunks.append({
            "text": chunk_text,
            "source": f"FAQ: {source}"
        })

    return chunks

chunks = load_chunking()

texts = [chunk["text"] for chunk in chunks]


model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
embeddings = model.encode(texts)

embeddings = np.array(embeddings).astype("float32")
print(embeddings.shape)

