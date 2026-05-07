# tools.py

import json
import re

def clean_json(text):
    # remove markdown if present
    text = re.sub(r"```json|```", "", text)
    return text.strip()

def generate_quiz(topic, llm, retries=2, difficulty="medium"):

    prompt = f"""
You are an expert teacher creating a quiz.

Generate EXACTLY 3 high-quality multiple-choice questions on: {topic}.

Difficulty: {difficulty}
- easy → basic definitions
- medium → conceptual understanding
- hard → tricky or application-based

STRICT RULES:
- Each question must have EXACTLY 4 options (A, B, C, D)
- Only ONE option must be correct
- The correct answer must be factually accurate
- Options must be clear and non-overlapping
- Avoid ambiguity and trick wording
- Use standard terminology

CRITICAL VALIDATION (VERY IMPORTANT):
- The "answer" MUST exactly match the correct option key (A/B/C/D)
- Double-check that the selected answer is truly correct
- Ensure explanation (mentally) matches the chosen answer
- DO NOT contradict yourself

OUTPUT FORMAT:
- Return ONLY valid JSON
- NO markdown
- NO explanations
- NO extra text

Format:
[
  {{
    "question": "...",
    "options": {{
      "A": "...",
      "B": "...",
      "C": "...",
      "D": "..."
    }},
    "answer": "A"
  }}
]
"""

    for attempt in range(retries + 1):
        response = llm.invoke(prompt)
        cleaned = clean_json(response.content)

        try:
            quiz_data = json.loads(cleaned)

            if validate_quiz(quiz_data):
                return quiz_data

        except:
            pass

    return None

def validate_quiz(quiz):

    if not isinstance(quiz, list):
        return False

    for q in quiz:
        if "question" not in q or "options" not in q or "answer" not in q:
            return False

        options = q["options"]

        # check exact keys
        if set(options.keys()) != {"A", "B", "C", "D"}:
            return False

        # check answer validity
        if q["answer"] not in options:
            return False

    return True


def run_tools(query: str) -> str:
    """Handle simple tool-style requests like arithmetic or basic conversion."""
    text = query.lower()

    # Basic arithmetic support
    if any(op in query for op in ["+", "-", "*", "/"]):
        try:
            # Allow only digits, operators, parentheses, dots, and spaces
            safe_expr = re.sub(r"[^0-9\.\+\-\*\/\(\) ]", "", query)
            result = eval(safe_expr, {"__builtins__": {}})
            return f"✅ Result: {result}"
        except Exception:
            return "❌ I couldn't evaluate that expression. Please use only numbers and + - * /."

    if "calculate" in text or "solve" in text:
        return "❌ Calculator support is limited. Try using a simple arithmetic expression like '5 + 3'."

    if "time" in text:
        from datetime import datetime
        return f"🕒 Current time: {datetime.now().strftime('%H:%M:%S')}"

    if "weather" in text:
        return "🌤️ Weather lookup is not available in this demo."

    return "🛠 Tool feature coming soon"
