def route_query(query: str, has_retriever: bool = False) -> str:

    query_lower = query.lower()

    # ---------------- QUIZ ----------------
    quiz_keywords = [
        "quiz", "test me", "mcq", "question", "practice"
    ]
    if any(word in query_lower for word in quiz_keywords):
        return "QUIZ"

    # ---------------- TOOLS ----------------
    tool_keywords = [
        "calculate", "solve", "add", "multiply", "divide",
        "weather", "time", "convert"
    ]
    if any(word in query_lower for word in tool_keywords):
        return "TOOLS"

    # ---------------- RAG ----------------
    if has_retriever:
        # If PDF is loaded → prefer RAG for learning queries
        return "RAG"

    # ---------------- CHAT ----------------
    return "CHAT"