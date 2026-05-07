# 🧠 AI Study Assistant (Agentic AI + Hybrid RAG)

An intelligent AI-powered study assistant that helps users **learn, practice, and improve** using a **Hybrid Retrieval-Augmented Generation (RAG)** pipeline, adaptive quizzes, and memory tracking.

---

## 🚀 Features

* 📄 **Chat with PDFs (Hybrid RAG)**

  * Upload any PDF and ask questions
  * Combines semantic search (embeddings) with efficient retrieval
  * Provides context-aware and accurate answers

* 💬 **General AI Chat**

  * Ask questions across any domain
  * Smart handling of ambiguous queries

* 🧠 **Adaptive Quiz System**

  * Generate MCQ quizzes on any topic
  * Instant evaluation with explanations

* 📊 **Weak Topic Tracking**

  * Identifies topics you struggle with
  * Suggests revision automatically

* 🔀 **Intelligent Routing**

  * Automatically decides:

    * Chat
    * RAG
    * Quiz
    * Tools

* ⚡ **Fast LLM Integration**

  * Powered by Groq (LLaMA 3.1)

* 🎨 **Streamlit UI**

  * Clean chat interface
  * PDF upload support
  * Loading animations

---

## 🔍 Hybrid RAG Architecture

This project uses a **Hybrid Retrieval-Augmented Generation (RAG)** approach:

* 🔎 **Semantic Search** using HuggingFace embeddings  
* 📂 **Vector Database** using FAISS  
* ⚡ **Efficient Chunk Retrieval** for relevant context  
* 🤖 **LLM Generation** using retrieved knowledge  

This improves:
- Answer accuracy  
- Context relevance  
- Performance over basic RAG systems  

---

## 🧠 How It Works

1. **User Input**
2. **Router decides mode**
3. **Agent processes query**
4. **Hybrid RAG retrieves relevant chunks**
5. **LLM generates response**
6. **Memory updates weak topics**

---

## 🛠 Tech Stack

* Python
* Streamlit
* LangChain
* FAISS (Vector DB - Hybrid Retrieval)
* HuggingFace Embeddings
* Groq API (LLaMA 3.1)

---

## 📂 Project Structure

1. **app.py # Streamlit UI**
2. **main.py # CLI version**
3. **agent.py # Core agent logic**
4. **router.py # Query routing**
5. **rag_pipeline.py # Hybrid RAG implementation**
6. **tools.py # Quiz + utilities**
7. **memory.py # Weak topic tracking**
8. **llm.py # LLM loader**
9. **requirements.txt # Dependencies**


---

## ⚙️ Installation

```bash
git clone https://github.com/your-username/ai-study-assistant.git
cd ai-study-assistant
pip install -r requirements.txt
```

## Run the App

```bash
streamlit run app.py
```