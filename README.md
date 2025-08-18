# EMPIRE — Full Stack Upgrade (Phase 2/3/4)

This package contains an upgraded EMPIRE with:
- FastAPI backend (chat, reminders, WhatsApp webhook, memory)
- Vector memory (sentence-transformers + FAISS)
- APScheduler reminders
- Telegram + Twilio WhatsApp clients (bridge)
- Streamlit front-end (streamlit_app.py) to run on Streamlit Cloud (UI)
- Wakeword hotkey script for desktop (Ctrl+Space)

## Quick local run (backend)
1. python -m venv .venv
2. source .venv/bin/activate  # Windows use .venv\Scripts\activate
3. pip install -r requirements.txt
4. export OPENAI_API_KEY=sk-...        # optional (for smarter chat)
5. uvicorn app.main:app --host 0.0.0.0 --port 8800

## Streamlit front-end deploy (Streamlit Cloud)
- Push this repo to GitHub and deploy streamlit_app.py on share.streamlit.io
- Set the env var EMPIRE_API to the public URL of your backend (e.g., https://empire-backend.up.railway.app)

## WhatsApp (Twilio) sandbox
- Use Twilio WhatsApp sandbox and point webhook to /webhooks/twilio/whatsapp
- For proactive sends, set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_FROM
- For Telegram, set TELEGRAM_BOT_TOKEN and run app/clients/telegram_bot.py (pointing to EMPIRE_API)

## Notes & Next steps
- The speech module is placeholder. Replace with Whisper (STT) and ElevenLabs/Coqui (TTS) for real voice.
- Vector memory requires sentence-transformers + faiss; may be heavy for free hosts.
- To run 24/7, deploy backend to Railway, Render, or Fly.io and put EMPIRE_API in Streamlit app secrets.
