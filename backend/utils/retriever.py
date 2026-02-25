import json
from pathlib import Path
from sentence_transformers import SentenceTransformer
from utils.vector_math import cosine_similarity

# ✅ Load embedding model (local embedding)
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

# ✅ Load vector store
vector_path = Path("data/vector_store.json")

with open(vector_path, "r") as f:
    vector_store = json.load(f)


# ✅ Retrieval function (production style)
def retrieve_top_k(query, k=3, threshold=0.15):
    """
    Retrieve top-k most relevant chunks using cosine similarity.
    Applies similarity threshold to avoid hallucination.
    """

    # Convert query to embedding
    query_vector = embed_model.encode(query).tolist()

    # Compute similarity for each stored chunk
    results = []

    for item in vector_store:
        score = cosine_similarity(query_vector, item["embedding"])

        results.append({
            "score": score,
            "content": item["content"],
            "title": item["title"]
        })

    # ✅ Sort all results
    sorted_all = sorted(results, key=lambda x: x["score"], reverse=True)

    # ✅ Debug logging (assignment + production)
    print("\n===== RETRIEVAL DEBUG =====")
    print("Query:", query)

    for item in sorted_all[:5]:
        print(
            "Score:", round(item["score"], 3),
            "| Title:", item["title"],
            "|", item["content"][:60]
        )

    # ✅ Apply threshold (anti-hallucination)
    filtered = [r for r in sorted_all if r["score"] >= threshold]

    print("Filtered chunks:", len(filtered))
    print("===========================\n")

    return filtered[:k]