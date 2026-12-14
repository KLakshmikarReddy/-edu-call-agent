# 🎓 EduCall Agent — Multilingual AI Calling Agent for Admissions

Anyone calls the institution number → agent greets → parent speaks in **their own language**
(Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, Marathi, English…) → agent detects language,
answers fees/admissions/course/hostel questions from a grounded knowledge base, captures the
enquiry into a counsellor CRM, and replies **in the same language**.

## Architecture
```mermaid
flowchart LR
  P[Parent phone call] --> T[Twilio Voice<br/>speech-to-text]
  T -->|webhook /voice/respond| A[FastAPI Agent]
  A --> L[Language detection<br/>script + hints]
  A --> R[RAG knowledge base<br/>fees/admissions JSON]
  R --> LLM[Optional LLM polish<br/>facts only, no invention]
  LLM --> A
  A -->|TwiML Say in parent language| T
  A --> C[(SQLite CRM<br/>enquiries)]
  C --> D[Admin dashboard]
  W[Web chat + mic] --> A
```

## Features
- 📞 Real phone calls via Twilio Voice webhook (`/voice/incoming`, `/voice/respond`), speech in/out
- 🌍 Language auto-detection (Unicode script + Roman-script hints), reply in same language
- 📚 Grounded RAG answers — fees/dates only from `data/knowledge.json`, never invented; unknown → counsellor callback
- 🗂️ Enquiry capture (phone, course, language, transcript) → CRM API + dashboard
- 💬 Web demo with mic + voice reply, no phone needed
- 🐳 Docker, tests, `.env.example` (no secrets in repo)

## Run locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload   # open http://localhost:8000
pytest -q
# or: docker compose up --build
```
Try: `fees entha?` · `फीस कितनी है?` · `admission documents?` · `hostel fee?`

## Go live on a real number
1. Deploy (Render/Railway/VPS) → get public HTTPS URL.
2. Buy a Twilio number, set Voice webhook to `https://YOUR-DOMAIN/voice/incoming` (POST).
3. Optional: set `OPENAI_API_KEY` for natural LLM replies in the parent's language.
4. Edit `data/knowledge.json` with your institution's real fees/courses.

## Honest status
Code + tests verified locally. **Live phone call not tested** — needs Twilio number + deployment (steps above).
Production upgrades: ChromaDB/FAISS embeddings, WhatsApp follow-up, counsellor assignment, call recording consent.

Built by Kambam Lakshmikar Reddy — B.Tech CSE (AI), SupportGPT / RockyBot builder.
