import re
from .db import connect

STOP = {"this","that","with","from","have","will","your","into","when","what","where","then","than","they","them","should","could","would","about","there","their","which","while","using","code","task"}
def terms(s: str):
    return {w for w in re.findall(r"[a-zA-Z_][a-zA-Z0-9_]{2,}", s.lower()) if w not in STOP}

def retrieve(repo: str, query: str, limit: int = 5):
    q = terms(query)
    with connect() as con:
        rows = con.execute("SELECT * FROM memories WHERE repo=? ORDER BY created_at DESC LIMIT 250", (repo,)).fetchall()
    ranked=[]
    for row in rows:
        words=terms(row["content"])
        overlap=len(q & words) / max(1, len(q | words))
        score=overlap * 0.8 + float(row["confidence"]) * 0.2
        if overlap > 0 or not q:
            ranked.append((score, dict(row)))
    ranked.sort(key=lambda x:x[0], reverse=True)
    return [dict(item, relevance=round(score,3)) for score,item in ranked[:limit]]

def store(repo: str, kind: str, content: str, task_id: str | None = None, confidence: float = .7):
    if not content.strip(): return
    with connect() as con:
        # Lightweight deduplication for the MVP; preserve distinct evidence and provenance.
        existing=con.execute("SELECT id FROM memories WHERE repo=? AND content=?", (repo,content)).fetchone()
        if existing: return existing["id"]
        cur=con.execute("INSERT INTO memories(repo,kind,content,source_task,confidence) VALUES(?,?,?,?,?)", (repo,kind,content[:5000],task_id,max(0,min(1,confidence))))
        return cur.lastrowid

def list_memories(repo: str, limit: int = 50):
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT * FROM memories WHERE repo=? ORDER BY created_at DESC LIMIT ?", (repo,limit)).fetchall()]
