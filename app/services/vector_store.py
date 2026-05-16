import faiss
import numpy as np


# def create_faiss_index(embeddings):
#     dimension = embeddings.shape[1]

#     index = faiss.IndexFlatL2(dimension)
#     index.add(embeddings)

#     return index

# def search(index, query_embedding, k = 3):
#     distances, indices = index.search(query_embedding,k)
#     return indices

def create_faiss_index(embeddings):

    embeddings = embeddings.astype("float32")

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)

    index.add(embeddings)

    return index


def search(index, query_embedding, k=3, threshold=5):

    query_embedding = np.array(query_embedding)\
        .astype("float32")\
        .reshape(1, -1)

    distances, indices = index.search(query_embedding, k)
    print(distances)
    print(indices)

    filtered_results = []

    for i, distance in enumerate(distances[0]):

            filtered_results.append({
                "index": int(indices[0][i]),
                "distance": float(distance)
            })

    return filtered_results