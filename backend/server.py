import os
from google import genai
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from pydantic import BaseModel
from utils.retriever import retrieve_top_k
from transformers import pipeline


# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()


# -----------------------------
# Gemini client
# -----------------------------
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# -----------------------------
# Local fallback LLM
# -----------------------------
local_llm = pipeline(
    "text2text-generation",
    model="google/flan-t5-small"
)


# -----------------------------
# FastAPI app
# -----------------------------
app = FastAPI()


# -----------------------------
# CORS for frontend
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Session memory
# -----------------------------
session_memory = {}


# -----------------------------
# Request schema
# -----------------------------
class ChatRequest(BaseModel):
    sessionId: str
    message: str


# -----------------------------
# Query rewriting
# -----------------------------
def rewrite_query(user_query, history_text):

    rewrite_prompt = f"""
Rewrite the question to be clear and specific for document search.

Conversation:
{history_text}

Question:
{user_query}

Rewritten question:
"""

    try:
        rewrite_response = client.models.generate_content(
            model="models/gemini-2.5-flash",
            contents=rewrite_prompt
        )
        return rewrite_response.text.strip()

    except Exception as e:
        print("Rewrite error:", str(e))
        return user_query


# -----------------------------
# Chat API
# -----------------------------
@app.post("/api/chat")
def chat(request: ChatRequest):

    user_query = request.message
    session_id = request.sessionId

    # Create session if not exists
    if session_id not in session_memory:
        session_memory[session_id] = []

    chat_history = session_memory[session_id]

    # Store user message
    chat_history.append({"role": "user", "content": user_query})
    session_memory[session_id] = chat_history[-5:]
    chat_history = session_memory[session_id]

    # Build conversation history
    history_text = "\n".join(
        [f"{m['role']}: {m['content']}" for m in chat_history]
    )

    # Rewrite query
    rewritten_query = rewrite_query(user_query, history_text)
    print("Rewritten Query:", rewritten_query)

    # -----------------------------
    # Retrieval
    # -----------------------------
    retrieved = retrieve_top_k(rewritten_query)

    vector_context = ""
    for i, item in enumerate(retrieved):
        vector_context += f"Document {i+1}:\n{item['content']}\n\n"

    # Fallback if no context
    if vector_context.strip() == "":
        return {
            "reply": "I do not know based on the provided documents.",
            "tokensUsed": 0,
            "retrievedChunks": 0,
            "sources": [],
            "highlights": []
        }

    # -----------------------------
    # Prompt design
    # -----------------------------
    prompt = f"""
You are a helpful AI assistant.

Answer ONLY from the given documents.
Do not use outside knowledge.

If the answer is not in the documents, say:
"I do not know based on the provided documents."

Give a clear and complete sentence.

Documents:
{vector_context}

Question:
{user_query}

Answer:
"""

    # -----------------------------
    # Gemini generation + fallback
    # -----------------------------
    try:
        gemini_response = client.models.generate_content(
            model="models/gemini-2.5-flash",
            contents=prompt
        )

        response = gemini_response.text.strip()

        tokens_used = 0
        if hasattr(gemini_response, "usage_metadata"):
            tokens_used = gemini_response.usage_metadata.total_token_count

    except Exception as e:
        print("Gemini failed. Switching to local model:", str(e))

        # Local fallback
        local_output = local_llm(
            prompt,
            max_length=200,
            do_sample=False
        )

        response = local_output[0]["generated_text"]
        tokens_used = 0

    # Save assistant reply
    chat_history.append({"role": "assistant", "content": response})
    session_memory[session_id] = chat_history[-5:]

    # Sources + highlights
    sources = [item["title"] for item in retrieved]
    highlights = [item["content"] for item in retrieved]

    return {
        "reply": response,
        "tokensUsed": tokens_used,
        "retrievedChunks": len(retrieved),
        "sources": sources,
        "highlights": highlights
    }