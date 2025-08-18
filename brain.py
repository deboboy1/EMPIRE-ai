import sqlite3, os, time
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "empire.db")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS notes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        text TEXT NOT NULL,
        created_at REAL NOT NULL
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS tags(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        note_id INTEGER,
        tag TEXT,
        FOREIGN KEY(note_id) REFERENCES notes(id)
    )''')
    con.commit()
    con.close()

def add_note(text: str, tags: list[str] = []):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("INSERT INTO notes(text, created_at) VALUES(?, ?)", (text, time.time()))
    nid = cur.lastrowid
    for t in tags:
        cur.execute("INSERT INTO tags(note_id, tag) VALUES(?, ?)", (nid, t.lower()))
    con.commit()
    con.close()
    return int(nid)

def search_notes(q: str):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    qlike = f"%{q.lower()}%"
    cur.execute('''SELECT n.id, n.text, n.created_at, GROUP_CONCAT(t.tag) as tags
                   FROM notes n LEFT JOIN tags t ON n.id = t.note_id
                   WHERE lower(n.text) LIKE ? OR lower(t.tag) LIKE ?
                   GROUP BY n.id ORDER BY n.created_at DESC''', (qlike, qlike))
    rows = cur.fetchall()
    con.close()
    return [{"id": r[0], "text": r[1], "created_at": r[2], "tags": (r[3] or "").split(",") if r[3] else []} for r in rows]
