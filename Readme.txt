🏗 Architecture Diagram

Below is the high-level architecture of the IntelliRAG system:

             ┌──────────────────────────┐
             │        User Query        │
             └────────────┬─────────────┘
                          │
                          ▼
                ┌───────────────────┐
                │   Frontend (UI)   │
                │  Chat Interface   │
                └────────┬──────────┘
                         │ API Request
                         ▼
               ┌──────────────────────┐
               │   FastAPI Backend    │
               │  /api/chat Endpoint  │
               └────────┬─────────────┘
                        │
                        ▼
              ┌───────────────────────┐
              │  Query Rewriting      │
              │  (Improves Retrieval) │
              └────────┬──────────────┘
                       │
                       ▼
         ┌──────────────────────────────┐
         │ Embedding Generation         │
         │ Sentence Transformers        │
         └─────────────┬────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  Vector Similarity Search     │
        │  Cosine Similarity            │
        └─────────────┬─────────────────┘
                      │
                      ▼
        ┌───────────────────────────────┐
        │ Threshold Filtering           │
        │ Prevent Hallucination         │
        └─────────────┬─────────────────┘
                      │
                      ▼
        ┌───────────────────────────────┐
        │ Context Injection             │
        │ + Conversation Memory         │
        └─────────────┬─────────────────┘
                      │
                      ▼
        ┌───────────────────────────────┐
        │  Gemini LLM API               │
        │  Grounded Response            │
        └─────────────┬─────────────────┘
                      │
                      ▼
             ┌──────────────────────────┐
             │ Response + Sources +     │
             │ Tokens + Transparency    │
             └──────────────────────────┘

This architecture ensures scalable, grounded, and explainable AI responses.

🔥 RAG Workflow Explanation

The system follows a Retrieval-Augmented Generation pipeline to ensure that answers are accurate and grounded.

The user submits a query through the chat interface.

The query is rewritten to improve semantic clarity and retrieval accuracy.

The rewritten query is converted into vector embeddings.

A vector similarity search retrieves the most relevant document chunks.

A similarity threshold filters irrelevant or low-confidence results.

Retrieved context is injected into a structured prompt.

The Large Language Model generates a grounded response.

Sources and token usage are returned for transparency.

The frontend displays the answer along with relevant document references.

This workflow ensures factual accuracy and minimizes hallucinations.

🧩 Embedding Strategy

The system uses semantic embeddings to represent both documents and user queries in a vector space.

Key steps:

Documents are chunked into smaller segments (300–500 tokens).

Each chunk is converted into embeddings using Sentence-Transformers.

User queries are also embedded dynamically.

Similarity between query and document vectors determines relevance.

Advantages:

Captures semantic meaning rather than keyword matching.

Handles paraphrasing and natural language variation.

Improves retrieval accuracy in real-world scenarios.

This approach ensures that the system retrieves contextually relevant information.

🔎 Similarity Search Explanation

The system uses cosine similarity to measure how closely a document chunk matches the user query.

Process:

Convert the query into a vector representation.

Compute cosine similarity with stored document embeddings.

Rank results by similarity score.

Retrieve the top-k relevant chunks.

Apply a similarity threshold to prevent low-confidence matches.

This method ensures:

Accurate and relevant retrieval.

Reduced hallucinations.

Reliable and grounded responses.

Threshold filtering plays a key role in improving trust and system reliability.

🤖 Prompt Design Reasoning

Prompt engineering is critical to controlling LLM behaviour and ensuring grounded responses.

The prompt is structured to include:

Retrieved document context.

Conversation history.

User query.

Explicit grounding instructions.

Example design goals:

Prevent use of external knowledge.

Encourage factual responses.

Ensure clarity and completeness.

Maintain context across multiple turns.

The prompt also includes fallback instructions if the answer is not present in the retrieved context.
This reduces hallucinations and ensures safe behaviour.

⚙️ Setup Instructions
Step 1: Clone Repository
git clone https://github.com/your-username/rag-assistant.git
cd rag-assistant
Step 2: Backend Setup

Create a virtual environment and install dependencies:

cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Step 3: Add Gemini API Key

Create a .env file in the backend folder:

GEMINI_API_KEY=your_api_key_here
Step 4: Run Backend
uvicorn server:app --reload
Step 5: Run Frontend

Open:

frontend/index.html

in a browser.

This setup will start the full RAG system locally.

✅ Conclusion

This project demonstrates a production-grade Retrieval-Augmented Generation system that integrates semantic search, grounding, prompt engineering, and transparency. The architecture aligns with modern enterprise AI systems and highlights best practices in building reliable and explainable AI assistants.