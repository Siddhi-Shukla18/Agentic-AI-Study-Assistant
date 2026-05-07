from rag_pipeline import setup_rag_pipeline
from agent import agent
from router import route_query
from llm import load_llm   # ✅ NEW (you must create this)


def main():
    print("\n🤖 AI Study Assistant Ready!\n")

    print("Choose mode:")
    print("1. 📄 Chat with PDF (RAG)")
    print("2. 💬 Normal Chat (No PDF)")

    choice = input("Enter choice (1 or 2): ")

    retriever, llm = None, None

    # -------------------------
    # MODE 1: RAG
    # -------------------------
    if choice == "1":
        FILE_PATH = input("📂 Enter your PDF file path (or type 'exit'): ")

        if FILE_PATH.lower() == "exit":
            print("Goodbye!")
            return

        try:
            retriever, llm = setup_rag_pipeline(FILE_PATH)
            print("\n✅ File loaded successfully!\n")

        except Exception as e:
            print("❌ Error loading file:", e)
            return

    # -------------------------
    # MODE 2: CHAT ONLY
    # -------------------------
    else:
        print("\n💬 Chat mode activated (no PDF)\n")
        retriever = None
        llm = load_llm()   # ✅ FIXED

    # -------------------------
    # CHAT LOOP
    # -------------------------
    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        mode = route_query(user_input, has_retriever=bool(retriever))

        # -------------------------
        # ROUTING
        # -------------------------
        if mode in ["RAG", "QUIZ", "TOOLS"]:
            response = agent(user_input, retriever, llm, mode)

        else:
            prompt = f"""
You are a helpful and intelligent assistant.

If a query is unclear or has multiple meanings:
- Try to infer the most relevant meaning
- If still unclear, briefly mention alternatives

Keep answers clear and focused.

User: {user_input}
"""

            llm_response = llm.invoke(prompt)
            response = llm_response.content if hasattr(llm_response, "content") else str(llm_response)

        print("\nAI:", response, "\n")

if __name__ == "__main__":
    main()