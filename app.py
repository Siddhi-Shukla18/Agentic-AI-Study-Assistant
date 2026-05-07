import streamlit as st
from rag_pipeline import setup_rag_pipeline
from agent import agent
from router import route_query
from llm import load_llm

st.set_page_config(page_title="AI Study Assistant", layout="wide")

st.title("🧠 AI Study Assistant")

# -------------------------
# SESSION STATE
# -------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "retriever" not in st.session_state:
    st.session_state.retriever = None

if "llm" not in st.session_state:
    st.session_state.llm = load_llm()

# -------------------------
# SIDEBAR (UPLOAD)
# -------------------------
st.sidebar.header("📄 Upload PDF")

uploaded_file = st.sidebar.file_uploader("Upload your PDF", type="pdf")

if uploaded_file:
    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.read())

    with st.spinner("📄 Processing your PDF... This may take a few seconds..."):
        st.session_state.retriever, st.session_state.llm = setup_rag_pipeline("temp.pdf")

    st.sidebar.success("✅ PDF Loaded!")

# -------------------------
# CHAT DISPLAY
# -------------------------
for chat in st.session_state.chat_history:
    st.chat_message(chat["role"]).write(chat["content"])

# -------------------------
# INPUT BOX
# -------------------------
user_input = st.chat_input("Ask something...")

if user_input:
    st.chat_message("user").write(user_input)

    # routing
    mode = route_query(user_input, st.session_state.retriever is not None)

    # response
    if mode in ["RAG", "QUIZ"]:
        response = agent(
            user_input,
            st.session_state.retriever,
            st.session_state.llm,
            mode
        )
    else:
        response = st.session_state.llm.invoke(user_input).content

    st.chat_message("assistant").write(response)

    # save history
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    st.session_state.chat_history.append({"role": "assistant", "content": response})