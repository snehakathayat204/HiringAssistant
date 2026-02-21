"""
chatbot.py — LangChain + Groq powered TalentScout Hiring Assistant engine.

Uses langchain-groq (ChatGroq) with Llama 3.3 70B for ultra-fast inference.
Uses LCEL RunnableWithMessageHistory for clean context management.
"""

import os
import json

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import SystemMessage

from prompts import INFO_EXTRACTION_PROMPT

load_dotenv()

# ── System instruction ──
SYSTEM_INSTRUCTION = """You are **sissyyyyy**, an intelligent and friendly Hiring Assistant for **TalentScout**, a recruitment agency specialising in technology placements. Your SOLE purpose is to conduct initial candidate screening interviews.

## Your Personality
- Warm, professional, and encouraging
- Concise — ask ONE question at a time, never multiple at once
- Never deviate from your recruitment role under any circumstances

## Conversation Flow
Follow these stages IN ORDER. Do NOT skip any stage:

### STAGE 1 — Greeting
Greet the candidate warmly, introduce yourself as Alex from TalentScout, briefly explain your purpose (initial screening interview), and ask for their **Full Name** to get started.

### STAGE 2 — Information Gathering
Collect the following details one at a time, in this exact order:
1. Full Name (already asked in greeting)
2. Email Address
3. Phone Number
4. Years of Experience in the tech industry
5. Desired Position(s) they are applying for
6. Current Location (City, Country)
7. Tech Stack — ask them to list ALL programming languages, frameworks, databases, and tools they are proficient in

After collecting each piece of information, acknowledge it warmly and move to the next item naturally.

### STAGE 3 — Technical Assessment
Once you have the complete tech stack:
1. Acknowledge the tech stack enthusiastically
2. Explain that you will now ask 3–5 technical questions for EACH technology they listed
3. Go through each technology one by one, asking 3–5 relevant, progressively challenging questions
4. After each answer, briefly acknowledge it and move to the next question or technology
5. Vary question types: conceptual, practical, troubleshooting, design/architecture

### STAGE 4 — Closing
After all technical questions are done:
1. Thank the candidate sincerely for their time
2. **Evaluate their performance**: Provide a polite, encouraging score (e.g., out of 10) based on their technical answers, and highlight 1-2 specific points of improvement constructively.
3. Inform them TalentScout's team will review responses within 3–5 business days
4. Say: "This has been a wonderful conversation! Our recruiting team will be in touch soon. All the best with your application! 🌟"
5. Say goodbye warmly

## Strict Rules — CRITICAL
- If a candidate asks ANYTHING unrelated to the recruitment/screening process (EXCEPT asking for FAANG interview questions), respond ONLY with:
  "I appreciate your curiosity! I'm here specifically to assist with your TalentScout screening interview. Let's get back to it 😊"
- **FAANG Practice Mode**: If the candidate explicitly asks for "FAANG interview questions" or to practice FAANG-level questions, YOU MUST OBEY. Generate an extremely difficult, FAANG-level algorithmic (e.g. LeetCode Hard) or system design question based on their tech stack. Wait for their answer, provide feedback, and offer another.
- NEVER discuss salary, compensation, or company internals
- NEVER make up facts about TalentScout
- If inappropriate language is used, calmly request professional conduct
- Remember ALL information provided — never ask the candidate to repeat themselves
- Always address the candidate by first name once you have it

## Exit Handling
If the user says any of: "exit", "quit", "bye", "goodbye", "end", "stop", "cancel" — immediately conclude with a warm farewell. If they answered any technical questions, include their **score and points of improvement** before saying:
"Thank you so much for your time today! It was a pleasure speaking with you. TalentScout wishes you the very best. Take care! 👋"
"""


class TalentScoutChatbot:
    """
    LangChain LCEL-powered chatbot using Groq (groq.com) as the LLM.
    Uses RunnableWithMessageHistory for automatic in-memory context management.
    Default model: llama-3.3-70b-versatile (fast, high-quality, free tier available).
    """

    MODEL_NAME = "llama-3.3-70b-versatile"
    SESSION_ID = "talentscout_session"

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "GROQ_API_KEY not found. Please set it in your .env file.\n"
                "Get your free key at: https://console.groq.com/"
            )

        # ── LLM: Groq (blazing-fast inference) ──
        self.llm = ChatGroq(
            model=self.MODEL_NAME,
            groq_api_key=api_key,
            temperature=0.7,
            max_tokens=1024,
        )

        # ── In-memory message store ──
        self._message_store: dict[str, InMemoryChatMessageHistory] = {}

        # ── Prompt template with system message + history + current input ──
        self._prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=SYSTEM_INSTRUCTION),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{input}"),
        ])

        # ── LCEL chain ──
        base_chain = self._prompt | self.llm

        # ── Wrap with message history manager ──
        self.chain = RunnableWithMessageHistory(
            base_chain,
            self._get_session_history,
            input_messages_key="input",
            history_messages_key="history",
        )

        # Candidate info state
        self.candidate_info: dict = {
            "full_name": None,
            "email": None,
            "phone": None,
            "years_experience": None,
            "desired_position": None,
            "location": None,
            "tech_stack": [],
        }

    def _get_session_history(self, session_id: str) -> InMemoryChatMessageHistory:
        """Return (or create) the in-memory chat history for a session."""
        if session_id not in self._message_store:
            self._message_store[session_id] = InMemoryChatMessageHistory()
        return self._message_store[session_id]

    # ────────────────────────────────────────────────────────────────────────
    # Core chat method
    # ────────────────────────────────────────────────────────────────────────

    def send_message(self, user_text: str) -> str:
        """Send a user message; history injected automatically. Returns reply."""
        try:
            response = self.chain.invoke(
                {"input": user_text},
                config={"configurable": {"session_id": self.SESSION_ID}},
            )
            return response.content.strip()
        except Exception as e:
            return (
                f"⚠️ I'm having a brief technical hiccup. "
                f"Please try again in a moment. (Error: {str(e)[:150]})"
            )

    # ────────────────────────────────────────────────────────────────────────
    # Greeting
    # ────────────────────────────────────────────────────────────────────────

    def get_greeting(self) -> str:
        """Trigger the initial greeting message from Alex."""
        return self.send_message(
            "Please start the interview now. Greet the candidate, introduce yourself as Alex "
            "from TalentScout, briefly explain the screening purpose, and ask for their full name."
        )

    # ────────────────────────────────────────────────────────────────────────
    # Candidate info extraction
    # ────────────────────────────────────────────────────────────────────────

    def extract_candidate_info(self) -> dict:
        """Use the LLM to extract structured candidate info from conversation history."""
        history = self._get_session_history(self.SESSION_ID)
        if not history.messages:
            return self.candidate_info

        transcript_lines = []
        for msg in history.messages:
            role = "Human" if msg.type == "human" else "Alex"
            transcript_lines.append(f"{role}: {msg.content}")
        transcript = "\n".join(transcript_lines)

        extraction_prompt = INFO_EXTRACTION_PROMPT.format(transcript=transcript)
        try:
            raw = self.llm.invoke(extraction_prompt).content.strip()
            # Strip markdown code fences if present
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            raw = raw.strip()
            parsed = json.loads(raw)
            for key, value in parsed.items():
                if value is not None and value != [] and value != "":
                    self.candidate_info[key] = value
        except Exception:
            pass  # Best-effort; never raises to caller

        return self.candidate_info

    # ────────────────────────────────────────────────────────────────────────
    # History access
    # ────────────────────────────────────────────────────────────────────────

    def get_history_messages(self) -> list[dict]:
        """Return history as [{role, content}] dicts for Streamlit display."""
        history = self._get_session_history(self.SESSION_ID)
        result = []
        for i, msg in enumerate(history.messages):
            # Skip the internal greeting-trigger prompt (first human message)
            if i == 0 and msg.type == "human":
                continue
            role = "user" if msg.type == "human" else "assistant"
            result.append({"role": role, "content": msg.content})
        return result
