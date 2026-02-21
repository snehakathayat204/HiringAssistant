# 🏢 TalentScout Hiring Assistant

An AI-powered recruitment chatbot built with **Streamlit**, **LangChain**, and **Groq (Llama-3.3-70b)**.

TalentScout acts as an intelligent first-round Technical Hiring Assistant. It conducts initial candidate screening, automatically gathers profile information (Name, Email, Tech Stack, etc.), and generates progressively challenging technical interview questions based *specifically* on the candidate's declared tech stack.

![TalentScout App UI](https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/Orchestration-LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Groq](https://img.shields.io/badge/LLM-Groq-F55036?style=for-the-badge)

---

## ✨ Features

- **Automated Interview Flow**: The chatbot naturally gathers 7 key pieces of information (Name, Email, Phone, Experience, Position, Location, Tech Stack) in a conversational manner.
- **Dynamic Technical Assessment**: Generates 3–5 tailored interview questions for *each* technology the candidate claims proficiency in.
- **FAANG Challenge Mode**: Candidates can explicitly request "FAANG interview questions" (e.g., LeetCode Hard or System Design), and the bot will generate an advanced algorithmic challenge.
- **Automated Evaluation**: At the end of the interview, the AI provides a polite score (out of 10) and 1–2 constructive points of improvement based on the candidate's answers.
- **Off-Topic Guardrails**: The bot strictly adheres to its recruitment persona and politely deflects any questions unrelated to the interview.
- **Resume & Reload Past Sessions**: Interrupted or completed interviews are saved locally. Recruiters or candidates can reload past sessions from the sidebar menu to view full transcripts.
- **GDPR-Aligned Data Storage**: Candidate profiles and transcripts are securely saved as JSON files upon session completion, with PII (Email & Phone) masked.
- **Premium Glassmorphism UI**: Beautiful, dark-mode Streamlit frontend with custom CSS chat bubbles, animated inputs, and a live-updating profile sidebar.

---

## 🛠️ Tech Stack & Architecture

- **Frontend**: [Streamlit](https://streamlit.io/) with custom HTML/CSS for advanced styling.
- **Orchestration**: [LangChain Core v1.x](https://python.langchain.com/) using LCEL (LangChain Expression Language).
- **LLM**: [Groq](https://groq.com/) using the ultra-fast `llama-3.3-70b-versatile` model.
- **Memory**: `RunnableWithMessageHistory` and `InMemoryChatMessageHistory` to maintain conversation context across Streamlit reruns.
- **Data Persistence**: Local JSON file storage in the `candidate_data/` directory.

### File Structure

```text
project_task/
├── app.py               # Streamlit UI, chat rendering, sidebar logic
├── chatbot.py           # LangChain engine, Groq LLM config, Memory management
├── prompts.py           # System prompts, Guardrails, Info extraction templates
├── data_handler.py      # Saving/Loading JSON records, PII masking (GDPR)
├── utils.py             # Chat display helpers, avatar mapping, exit triggers
├── .env                 # API Keys (Not tracked in git)
├── .env.example         # Template for .env file
├── requirements.txt     # Python dependencies
└── candidate_data/      # Auto-generated folder containing saved interviews
```

---

## 🚀 Setup Instructions

Follow these steps to run the application locally.

### 1. Prerequisites
- Python 3.9 or higher installed.
- A free API Key from Groq.

### 2. Clone/Download the Repository
Ensure all the `.py` files and `requirements.txt` are in the same directory.

### 3. Install Dependencies
Open your terminal/command prompt and run:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
1. Copy the `.env.example` file and rename it to `.env`.
2. Get your free Groq API key from the [Groq Console](https://console.groq.com/keys).
3. Paste the key into your `.env` file:
```env
GROQ_API_KEY=gsk_your_actual_api_key_here
```

### 5. Run the Application
Start the Streamlit server:
```bash
streamlit run app.py
```
The application will open automatically in your browser at `http://localhost:8501`.

---

## 💡 How to Use the App

### For Candidates (Taking the Interview)
1. **Start**: Just respond to Alex (the AI). It will ask for your Full Name to begin.
2. **Profile Gathering**: Answer the questions one by one (Email, Phone, Experience, etc.). **Tip**: The sidebar will update live as the AI extracts your info!
3. **Technical Assessment**: Once you provide your Tech Stack, Alex will quiz you on those specific technologies.
4. **FAANG Mode**: At any time, click the **"🧠 Give me a FAANG Question"** button in the sidebar to test yourself with an ultra-hard algorithmic challenge.
5. **Finish**: Type `bye`, `exit`, or `quit` to end the interview early, or complete all questions. You will receive a summary score and feedback, and a download button for your interview record will appear.

### For Recruiters (Reviewing Interviews)
1. Whenever a session ends, it is automatically saved to the `candidate_data/` folder.
2. Expand the **📂 Past Sessions** dropdown in the sidebar.
3. Select any candidate run (formatted as `Name (Date)`).
4. Click **Load Session** to instantly replace the UI state with that candidate's complete chat transcript and sidebar profile.

---

## 🔒 Privacy & Data Handling

TalentScout is designed with data privacy in mind:
- **Masking**: Emails are masked (e.g., `jo***@gmail.com`) and phone numbers are redacted except for the last 4 digits (e.g., `******6789`) before being saved to disk.
- **Local Storage**: All data relies on local hardware (`candidate_data/` folder). No candidate information is routed to third-party databases outside of the stateless LLM inference call to Groq. 

---

## 📝 License
This is a fictional prototype project created for demonstration purposes. Use and modify freely!
