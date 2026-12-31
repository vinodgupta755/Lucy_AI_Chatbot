
import streamlit as st
import requests

st.set_page_config(
    page_title="Lucy AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BACKEND_URL = "https://lucy-ai-chatbot.onrender.com"

# Load CSS
with open("assets/style.css", encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:
    st.markdown("## ✦ Lucy")

    if st.button("＋ New Chat", use_container_width=True):
        try:
            requests.post(f"{BACKEND_URL}/reset", timeout=10)
            st.session_state.messages = []
            st.rerun()
        except requests.RequestException:
            st.error("Backend is not connected.")

    st.divider()
    st.caption("Your personal AI companion")

# Welcome Header
if not st.session_state.messages:
    st.markdown(
        "<h1 style='text-align:center; padding-top:65px;'>"
        "Hey, I'm <span style='color:#a78bfa;'>Lucy.</span>"
        "</h1>"
        "<p style='text-align:center; color:#aaa9c0;'>"
        "Your intelligent AI companion.<br>"
        "Ask anything. Let's explore together."
        "</p>",
        unsafe_allow_html=True
    )

# Display conversation
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
prompt = st.chat_input("Message Lucy...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Lucy is thinking..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/chat",
                    json={"message": prompt},
                    timeout=120
                )

                response.raise_for_status()
                reply = response.json()["reply"]

            except requests.RequestException as error:
                reply = f"Connection error: {error}"

            st.markdown(reply)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })
