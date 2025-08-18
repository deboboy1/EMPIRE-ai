import os
from twilio.rest import Client
TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_FROM = os.environ.get("TWILIO_WHATSAPP_FROM")
_client = None
def _get_client():
    global _client
    if _client is None:
        _client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    return _client
def send_whatsapp(to_number: str, body: str):
    if not TWILIO_WHATSAPP_FROM:
        raise RuntimeError("Set TWILIO_WHATSAPP_FROM in env.")
    cli = _get_client()
    msg = cli.messages.create(from_=TWILIO_WHATSAPP_FROM, to=(to_number if to_number.startswith("whatsapp:") else f"whatsapp:{to_number}"), body=body)
    return {"sid": msg.sid}
