from fastapi import FastAPI, HTTPException, Body, Request, Form
from pydantic import BaseModel, Field
from typing import Optional, List
import os, time, uuid, logging

from . import brain, intents, messaging, speech, scheduler, vector_memory

# Optional OpenAI usage
try:
    import openai
    OPENAI_KEY = os.environ.get("OPENAI_API_KEY")
    if OPENAI_KEY:
        openai.api_key = OPENAI_KEY
except Exception:
    openai = None

app = FastAPI(title="EMPIRE Full Stack", version="0.2")

class ChatIn(BaseModel):
    message: str

@app.on_event("startup")
async def startup():
    brain.init_db()
    scheduler.start()
    try:
        vector_memory.vec.init()
        vector_memory.vec.load_index()
    except Exception as e:
        print("[EMPIRE] Vector memory disabled:", e)

@app.post("/chat")
async def chat(req: ChatIn):
    # Primary brain: use OpenAI if key provided, else simple rule-based response + memory
    user = req.message
    # if we have OpenAI, ask it to reply in a "Debo-style" tone (you can adjust)
    if 'openai' in globals() and openai is not None and os.environ.get("OPENAI_API_KEY"):
        try:
            r = openai.ChatCompletion.create(
                model=os.environ.get("OPENAI_MODEL","gpt-4o-mini"),
                messages=[{"role":"system","content":"You are EMPIRE, a concise, helpful assistant who speaks like Debo's right-hand man."},
                          {"role":"user","content": user}],
                max_tokens=300,
                temperature=0.7,
            )
            reply = r.choices[0].message.content.strip()
        except Exception as e:
            reply = f"(OpenAI error: {e})"
    else:
        intent = intents.detect(user)
        reply = messaging.generate_reply(user, intent=intent, platform="web")
    # Store in memory (notes)
    brain.add_note(f"USER: {user}", tags=["chat"])
    brain.add_note(f"EMPIRE: {reply}", tags=["chat"])
    return {"reply": reply}

# Twilio WhatsApp webhook route (synchronous reply)
@app.post("/webhooks/twilio/whatsapp")
async def twilio_whatsapp_webhook(request: Request, From: str = Form(default=""), Body: str = Form(default="")):
    intent = intents.detect(Body or "")
    response_text = messaging.generate_reply(Body or "", intent=intent, platform="whatsapp")
    # TwiML response
    reply_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Message>{response_text}</Message>
</Response>"""
    return reply_xml

# Memory vector endpoints
class VecAddIn(BaseModel):
    texts: List[str]
@app.post("/memory/add")
async def add_memory(batch: VecAddIn):
    try:
        vector_memory.vec.add_texts(batch.texts)
        return {"ok": True, "added": len(batch.texts)}
    except Exception as e:
        raise HTTPException(500, f"Vector memory error: {e}")

@app.get("/memory/search")
async def search_memory(q: str, k: int = 5):
    try:
        res = vector_memory.vec.search(q, k=k)
        return {"ok": True, "results": res}
    except Exception as e:
        raise HTTPException(500, f"Vector memory error: {e}")

# Reminders API
class ReminderIn(BaseModel):
    text: str
    when_iso: str
    recurring_cron: Optional[str] = None

@app.post("/reminder")
async def create_reminder(r: ReminderIn):
    rid = scheduler.add(r.text, r.when_iso, r.recurring_cron)
    return {"ok": True, "reminder_id": rid}

@app.get("/reminder")
async def list_reminders():
    return {"ok": True, "reminders": scheduler.list_all()}

# Simple health
@app.get("/health")
async def health():
    return {"ok": True, "time": time.time()}
