from utils.retriever import retrieve_top_k

query = "What is the refund policy?"

results = retrieve_top_k(query)

print("Top results:")
for r in results:
    print("\nScore:", r["score"])
    print("Content:", r["content"])