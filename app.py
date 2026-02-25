import streamlit as st
import requests

st.set_page_config(page_title="RAG Assistant", page_icon="🤖")

st.title("🤖 RAG Chat Assistant")

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# User input
user_input = st.chat_input("Ask your question...")

if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    # Call FastAPI backend
    try:
        response = requests.post(
            "http://127.0.0.1:8000/api/chat",
            json={"message": user_input},
            timeout=30
        )

        answer = response.json()["response"]

    except:
        answer = "⚠️ Backend is not running!"

    # Show assistant message
    st.session_state.messages.append({"role": "assistant", "content": answer})

    with st.chat_message("assistant"):
        st.write(answer)