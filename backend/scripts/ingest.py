import json
from pathlib import Path
import os
from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer 
# Load local embedding model
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

# Load API key
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Load documents
docs_path = Path("data/docs.json")

with open(docs_path, "r") as f:
    documents = json.load(f)

# Chunking function
def chunk_text(text, chunk_size=300, overlap=50):
    words = text.split()
    chunks = []
    start = 0
    
    while start < len(words):
        end = start + chunk_size
        chunk = words[start:end]
        chunks.append(" ".join(chunk))
        start = end - overlap
    
    return chunks

# Create chunks
all_chunks = []

for doc in documents:
    chunks = chunk_text(doc["content"])
    for i, chunk in enumerate(chunks):
        all_chunks.append({
            "doc_id": doc["id"],
            "title": doc["title"],
            "chunk_id": i,
            "content": chunk
        })

print("Total chunks:", len(all_chunks))


# Generate embeddings
vector_store = []

for chunk in all_chunks:
    vector = embed_model.encode(chunk["content"]).tolist()

    vector_store.append({
        "doc_id": chunk["doc_id"],
        "title": chunk["title"],
        "chunk_id": chunk["chunk_id"],
        "content": chunk["content"],
        "embedding": vector
    })



print("Embedding generated for:", len(vector_store), "chunks")

# Save vector store
output_path = Path("data/vector_store.json")

with open(output_path, "w") as f:
    json.dump(vector_store, f)

print("Vector store saved successfully!")