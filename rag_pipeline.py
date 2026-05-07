# rag_pipeline.py

import os
from dotenv import load_dotenv

# Document loading
from langchain_community.document_loaders import PyPDFLoader

# Text splitting
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Embeddings
from langchain_community.embeddings import HuggingFaceEmbeddings

# Vector store
from langchain_community.vectorstores import FAISS

# Retrievers
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers.ensemble import EnsembleRetriever

# LLM (Groq)
from langchain_groq import ChatGroq


# ==============================
# Load Environment Variables
# ==============================
load_dotenv()


# ==============================
# Load Documents
# ==============================
def load_documents(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF not found at {file_path}")
    
    loader = PyPDFLoader(file_path)
    return loader.load()


# ==============================
# Split Documents
# ==============================
def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=200
    )
    return splitter.split_documents(documents)


# ==============================
# Embeddings
# ==============================
def create_embeddings():
    return HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )


# ==============================
# Vector Store (FAISS)
# ==============================
def create_vector_store(chunks, embeddings):
    if os.path.exists("faiss_index"):
        print("📂 Loading existing FAISS index...")
        return FAISS.load_local(
            "faiss_index",
            embeddings,
            allow_dangerous_deserialization=True
        )
    else:
        print("⚡ Creating new FAISS index...")
        vs = FAISS.from_documents(chunks, embeddings)
        vs.save_local("faiss_index")
        return vs


# ==============================
# Hybrid Retriever
# ==============================
def create_hybrid_retriever(vector_store, chunks):

    # Dense retriever
    dense_retriever = vector_store.as_retriever(
        search_kwargs={"k": 3}
    )

    # BM25 retriever
    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = 3

    # Ensemble
    retriever = EnsembleRetriever(
        retrievers=[bm25_retriever, dense_retriever],
        weights=[0.4, 0.6]
    )

    return retriever


# ==============================
# Load LLM
# ==============================
def load_llm():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")

    return ChatGroq(
        api_key=api_key,
        model="llama-3.1-8b-instant",
        temperature=0.2,
        max_tokens=1024
    )


# ==============================
# Setup Pipeline (IMPORTANT)
# ==============================
def setup_rag_pipeline(file_path):
    print("📄 Loading documents...")
    docs = load_documents(file_path)

    print("✂️ Splitting documents...")
    chunks = split_documents(docs)

    print("🔗 Creating embeddings...")
    embeddings = create_embeddings()

    print("🧠 Creating vector store...")
    vector_store = create_vector_store(chunks, embeddings)

    print("🔍 Creating hybrid retriever...")
    retriever = create_hybrid_retriever(vector_store, chunks)

    print("🤖 Loading LLM...")
    llm = load_llm()

    return retriever, llm


# ==============================
# RAG Answer Function
# ==============================
def rag_answer(query, retriever, llm):

    docs = retriever.invoke(query)

    # Remove duplicates
    unique_docs = []
    seen = set()

    for doc in docs:
        if doc.page_content not in seen:
            unique_docs.append(doc)
            seen.add(doc.page_content)

    # Filter + limit
    docs = [doc for doc in unique_docs if len(doc.page_content.strip()) > 50]
    docs = docs[:5]

    context = "\n\n".join([doc.page_content for doc in docs])
    
    if not context.strip():
        return "I couldn't find relevant information in the provided data."

    prompt = f"""
You are a friendly AI tutor helping a student understand concepts.

Use the provided context as your main source, but explain in your own words.

Instructions:
- Start with a clear and correct definition
- Then simplify it in an easy way
- Use examples or analogies
- Keep it engaging and beginner-friendly
- Avoid phrases like "the chapter says"
- Structure clearly
- If answer is not in context, say: "I don't know based on the provided data"

Context:
{context}

Question:
{query}

Answer:
"""

    response = llm.invoke(prompt)
    return response.content.strip()


# ==============================
# TOOL FUNCTION (Agent will use this)
# ==============================
def ask_rag(query, retriever, llm):
    return rag_answer(query, retriever, llm)