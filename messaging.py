from . import intents
def generate_reply(text: str, intent: str, platform: str, tone: str = "friendly"):
    if intent == "greeting":
        return "Hey! EMPIRE here. What can I help you remember or get done?"
    if intent == "schedule":
        return "Got it. I can set a reminder—tell me the time and date."
    if intent == "note":
        return "Saved. Tell me more or say 'done' to finish."
    if intent == "smalltalk":
        return "I'm here. Want me to help with something on your list?"
    return "Understood. I can save, remind, or draft a reply—what would you like?"
