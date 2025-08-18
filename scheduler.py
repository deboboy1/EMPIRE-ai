from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger
from datetime import datetime
import uuid, os, json

_sched = BackgroundScheduler()
_jobs = {}

def start():
    if not _sched.running:
        _sched.start()

def _fire(reminder_id, text):
    print(f"[EMPIRE] Reminder {reminder_id}: {text}")
    # TODO: hook into messaging to push to user (WhatsApp/Telegram/push)

def add(text, when_iso, recurring_cron=None):
    rid = str(uuid.uuid4())[:8]
    trigger = DateTrigger(run_date=when_iso)
    _sched.add_job(_fire, trigger=trigger, args=[rid, text], id=rid)
    _jobs[rid] = {"text": text, "when": when_iso, "recurring_cron": recurring_cron}
    return rid

def list_all():
    return _jobs
