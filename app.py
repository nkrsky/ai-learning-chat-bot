import streamlit as st
import uuid
import json
import requests
import time
import random
from typing import List, Dict, Any

# Initialize Ollama API connection
@st.cache_resource
def setup_ollama():
    return "http://localhost:11434"  # Default Ollama API endpoint

ollama_api = setup_ollama()

# Session state initialization
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
if "questions" not in st.session_state:
    st.session_state.questions = []
if "quiz_active" not in st.session_state:
    st.session_state.quiz_active = False
if "current_question" not in st.session_state:
    st.session_state.current_question = 0
if "user_answers" not in st.session_state:
    st.session_state.user_answers = []
if "quiz_completed" not in st.session_state:
    st.session_state.quiz_completed = False
if "topic" not in st.session_state:
    st.session_state.topic = ""
if "difficulty" not in st.session_state:
    st.session_state.difficulty = "beginner"  # Default difficulty
# Add question caching in session state
if "question_cache" not in st.session_state:
    st.session_state.question_cache = {}

# Generate questions function
def generate_questions(topic: str, difficulty: str) -> List[Dict[str, Any]]:
    # Cache questions by (topic, difficulty)
    cache_key = (topic, difficulty)
    if cache_key in st.session_state.question_cache:
        return st.session_state.question_cache[cache_key]

    prompt = (
        f"Generate 3 multiple choice questions about '{topic}' at {difficulty} difficulty. "
        "Each question must have 4 options (A, B, C, D) and only one correct answer. "
        "Return a JSON array of objects with: 'question', 'options', and 'correct_answer' (index 0-3)."
    )

    with st.spinner("Generating questions..."):
        response = requests.post(
            f"{ollama_api}/api/generate",
            json={
                "model": "llama3:latest",
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "temperature": 0.7,
                # Performance optimization parameters
                "num_predict": 256,  # Lower token count for 3 questions
                "num_ctx": 1024,     # Reduce context window further
                "repeat_penalty": 1.1,
                "top_k": 40,
                "top_p": 0.9
            }
        )

        if response.status_code == 200:
            response_json = response.json()
            response_text = response_json["response"]
        else:
            st.error(f"Error {response.status_code}: {response.text}")
            return []

    # Extract JSON from the response
    try:
        json_start = response_text.find('[')
        json_end = response_text.rfind(']') + 1
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            try:
                questions = json.loads(json_str)
            except json.JSONDecodeError as e:
                st.error(f"Invalid JSON in model response: {e}")
                return []
            # Filter options: only first 4 plausible string options
            for q in questions:
                filtered = []
                for opt in q.get("options", []):
                    if isinstance(opt, str):
                        opt_clean = opt.strip()
                        # Exclude empty, whitespace, or any option containing 'answer', 'option', or similar keywords
                        if opt_clean and not any(x in opt_clean.lower() for x in ["answer", "option", "correct", "response"]):
                            filtered.append(opt_clean)
                    if len(filtered) == 4:
                        break
                q["options"] = filtered
            st.session_state.question_cache[cache_key] = questions
            return questions
        else:
            st.error("Failed to parse questions from model response")
            return []
    except Exception as e:
        st.error(f"Unexpected error during JSON extraction: {e}")
        return []

# Evaluate answers function
def evaluate_answers() -> Dict[str, Any]:
    results = {
        "total": len(st.session_state.questions),
        "correct": 0,
        "incorrect": [],
        "correct_list": []
    }

    for i, (q, a) in enumerate(zip(st.session_state.questions, st.session_state.user_answers)):
        if a == int(q["correct_answer"]):
            results["correct"] += 1
            results["correct_list"].append(i + 1)
        else:
            results["incorrect"].append({
                "question_num": i + 1,
                "question": q["question"],
                "your_answer": q["options"][a],
                "correct_answer": q["options"][int(q["correct_answer"])]
            })

    return results

# Main app UI
st.markdown(
    """
    <style>
    .spectacles-center {
      display: flex;
      justify-content: center;
      align-items: center;
      width: 100%;
      margin: 0.6em 0;
    }
    .spectacles-emoji {
      font-size: 6.5em; /* large centered emoji */
      line-height: 1;
      display: inline-block;
      filter: drop-shadow(0 6px 10px rgba(0,0,0,0.25));
    }
    </style>
    <div class="spectacles-center" role="img" aria-label="Spectacles">
      <span class="spectacles-emoji">🕶️</span>
    </div>
    """,
    unsafe_allow_html=True
)

# Initialize chat
if not st.session_state.messages:
    st.session_state.messages.append({
        "role": "assistant",
        "content": "I'm Master. Name your subject, and let's see what you're made of. Don't disappoint me."
    })

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Difficulty selection UI before quiz starts
if not st.session_state.quiz_active:
    st.session_state.difficulty = st.selectbox(
        "Select difficulty level:",
        options=["beginner", "intermediate", "advanced"],
        format_func=lambda x: {
            "beginner": "Beginner (Easy)",
            "intermediate": "Intermediate (Medium)",
            "advanced": "Advanced (Hard)"
        }[x],
        key="difficulty_select"
    )

# Quiz UI
if st.session_state.quiz_active and not st.session_state.quiz_completed:
    st.subheader(f"Quiz on {st.session_state.topic}")

    # Show progress
    st.progress((st.session_state.current_question) / len(st.session_state.questions))

    if st.session_state.current_question < len(st.session_state.questions):
        question = st.session_state.questions[st.session_state.current_question]
        st.write(f"**Question {st.session_state.current_question + 1}**: {question['question']}")

        # Display options as radio buttons
        option_index = st.radio(
            "Select your answer:",
            options=range(len(question["options"])),
            format_func=lambda i: question["options"][i],
            key=f"q_{st.session_state.current_question}"
        )

        if st.button("Submit Answer", key=f"submit_{st.session_state.current_question}"):
            st.session_state.user_answers.append(option_index)
            st.session_state.current_question += 1
            st.rerun()

    else:  # All questions answered
        st.session_state.quiz_completed = True
        results = evaluate_answers()

        num_correct = results['correct']
        num_total = results['total']
        num_incorrect = num_total - num_correct
        result_message = f"Quiz Results: {num_correct} correct {num_incorrect} incorrect\n\n"

        if results['incorrect']:
            result_message += "❌ Incorrect answers:\n"
            for item in results['incorrect']:
                result_message += (
                    f"\nQuestion {item['question_num']}:\n"
                    f"{item['question']}\n"
                    f"Your answer: {item['your_answer']}\n"
                    f"Correct answer: {item['correct_answer']}\n"
                )
        else:
            result_message += "Perfect score! All answers correct. 🎉"

        # Use Markdown code block for proper line breaks
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"```\n{result_message}\n```"
        })

        # Funny corporate-style scolding message after 4 seconds if there are incorrect answers
        if results['incorrect']:
            time.sleep(4)
            scoldings = [
                "Looks like someone needs a coffee refill before the next round! ☕",
                "Oops, time to blame it on the long meetings! Better luck next question.",
                "Ahh!! missed the mark. Maybe someone distracted you! 📧"
            ]
            scolding_msg = random.choice(scoldings)
            st.session_state.messages.append({
                "role": "assistant",
                "content": scolding_msg
            })
            with st.chat_message("assistant"):
                st.write(scolding_msg)

        # Reset quiz state
        st.session_state.quiz_active = False
        st.session_state.quiz_completed = False
        st.session_state.current_question = 0
        st.session_state.user_answers = []
        st.session_state.questions = []

        st.rerun()

# Chat input
if not st.session_state.quiz_active:
    prompt = st.chat_input("Your response")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        # Generate questions based on topic
        st.session_state.topic = prompt
        questions = generate_questions(prompt, st.session_state.difficulty)

        if questions:
            # Store questions in session state
            st.session_state.questions = questions
            st.session_state.quiz_active = True

            response = f"I've created a quiz on {prompt} ({st.session_state.difficulty.capitalize()} difficulty). Let's start!"

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })
            with st.chat_message("assistant"):
                st.write(response)
        else:
            st.session_state.messages.append({
                "role": "assistant",
                "content": "I'm sorry, I couldn't generate questions on that topic. Could you try another topic?"
            })
            with st.chat_message("assistant"):
                st.write("I'm sorry, I couldn't generate questions on that topic. Could you try another topic?")

        st.rerun()
