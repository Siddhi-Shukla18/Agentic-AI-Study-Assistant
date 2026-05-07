# agent.py

import json
from tools import generate_quiz, run_tools   # ✅ FIXED (added run_tools)
from rag_pipeline import ask_rag
from memory import load_memory, save_memory


# =========================
# 🧠 QUIZ EXECUTION
# =========================
def run_quiz(user_input, llm, retriever):

    memory = load_memory()
    weak_topics = memory.get("weak_topics", [])

    quiz = generate_quiz(user_input, llm)

    if not quiz:
        return "❌ Error generating quiz. Try again."

    print("\n🧠 Quiz Time!\n")

    user_answers = []
    correct_answers = []

    # =========================
    # ASK QUESTIONS
    # =========================
    for i, q in enumerate(quiz, 1):
        print(f"Q{i}: {q['question']}")

        for key, value in q["options"].items():
            print(f"{key}) {value}")

        ans = input("Your answer: ").strip().upper()

        while ans not in ["A", "B", "C", "D"]:
            ans = input("⚠️ Please enter A/B/C/D: ").strip().upper()

        user_answers.append(ans)
        correct_answers.append(q["answer"])
        print()

    # =========================
    # EVALUATION
    # =========================
    score = 0
    print("\n📊 Results:\n")

    for i in range(len(quiz)):
        print(f"Q{i+1}: Your answer = {user_answers[i]}, Correct = {correct_answers[i]}")

        if user_answers[i] == correct_answers[i]:
            print("✅ Correct\n")
            score += 1
        else:
            print("❌ Wrong")

            topic = user_input.lower()
            for word in ["quiz", "explain", "test", "on", "about", "me"]:
                topic = topic.replace(word, "")
            topic = topic.strip()

            if topic and topic not in weak_topics:
                weak_topics.append(topic)

            explanation_prompt = f"""
Explain this in 2-3 simple lines:

Question: {quiz[i]['question']}
Correct Answer: {correct_answers[i]}
"""

            explanation = llm.invoke(explanation_prompt).content.strip()

            print("💡 Explanation:")
            print(explanation)
            print()

    # =========================
    # SAVE MEMORY
    # =========================
    memory["weak_topics"] = weak_topics
    save_memory(memory)

    # =========================
    # OPTIONAL HELP
    # =========================
    if score < len(quiz) / 2:
        print("⚠️ You should revise this topic!")

        choice = input("👉 Want explanation? (yes/no): ").strip().lower()

        if choice == "yes":
            if retriever:
                return ask_rag(f"Explain clearly: {user_input}", retriever, llm)
            else:
                return llm.invoke(f"Explain clearly: {user_input}").content

    return f"🎯 Your Score: {score}/{len(quiz)}"


# =========================
# 🤖 MAIN AGENT
# =========================
def agent(user_input, retriever, llm, mode):

    memory = load_memory()

    weak = ", ".join(set(memory.get("weak_topics", [])))
    weak_text = weak if weak else "No weak topics identified yet."

    weak_list = [w.strip().lower() for w in weak.split(",") if w.strip()]

    # -------------------------
    # 🧠 Weak topic awareness
    # -------------------------
    if weak_list and any(w in user_input.lower() for w in weak_list):
        print("🧠 This is one of your weak topics — focusing on it!")

    # -------------------------
    # 🔀 MODE HANDLING
    # -------------------------
    if mode == "RAG":

        if not retriever:
            return "⚠️ Please load a PDF to use document-based answers."

        enhanced_query = f"""
User weak topics: {weak_text}

Explain clearly in simple terms.
Focus more if it relates to weak areas.

Question:
{user_input}
"""
        return ask_rag(enhanced_query, retriever, llm)

    elif mode == "QUIZ":
        return run_quiz(user_input, llm, retriever)

    elif mode == "TOOLS":
        return run_tools(user_input)

    else:
        return llm.invoke(user_input).content   # ✅ FIXED


# =========================
# 🧠 SUGGEST WEAK TOPIC
# =========================
def suggest_weak_topic():
    memory = load_memory()
    weak_topics = memory.get("weak_topics", [])

    if weak_topics:
        return weak_topics[-1]

    return None