import uuid, httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .config import settings
from .db import init_db, connect
from .memory import retrieve, store, list_memories
from .providers import generate_code, review_code, ProviderError

app=FastAPI(title="AEGIS-CODE", version="0.1.0", description="Memory-augmented coding agent with independent Gemini review and isolated execution.")
app.mount("/static", StaticFiles(directory="static"), name="static")

class RunRequest(BaseModel):
    task: str = Field(min_length=5, max_length=8000)
    repo: str = Field(default="demo-repo", min_length=1, max_length=120)
    repo_context: str = Field(default="Python project. No repository files supplied.", max_length=25000)
    execute: bool = True

@app.on_event("startup")
def startup(): init_db()

@app.get("/")
def home(): return FileResponse("static/index.html")

@app.get("/health")
def health(): return {"status":"ok","service":"aegis-code"}

@app.get("/api/config")
def config_status():
    return {"anthropic_configured":bool(settings.anthropic_api_key),"gemini_configured":bool(settings.gemini_api_key),"anthropic_model":settings.anthropic_model,"gemini_model":settings.gemini_model}

@app.get("/api/memories")
def memories(repo: str="demo-repo"):
    return {"items":list_memories(repo)}

@app.get("/api/tasks")
def tasks(limit: int=20):
    with connect() as con:
        rows=con.execute("SELECT id,repo,request,status,created_at FROM tasks ORDER BY created_at DESC LIMIT ?",(max(1,min(limit,100)),)).fetchall()
    return {"items":[dict(r) for r in rows]}

@app.post("/api/run")
async def run_task(req: RunRequest):
    task_id=str(uuid.uuid4())
    memories_found=retrieve(req.repo, req.task, 5)
    try:
        code=generate_code(req.task,req.repo_context,memories_found)
        execution={"status":"not_run","stdout":"","stderr":""}
        if req.execute:
            try:
                async with httpx.AsyncClient(timeout=150) as client:
                    r=await client.post(settings.sandbox_url+"/execute",json={"code":code})
                    r.raise_for_status(); execution=r.json()
            except Exception as e:
                execution={"status":"unavailable","stdout":"","stderr":str(e)}
        review=review_code(req.task,code,execution)
        with connect() as con:
            con.execute("INSERT INTO tasks(id,repo,request,generated_code,review,execution,status) VALUES(?,?,?,?,?,?,?)",(task_id,req.repo,req.task,code,str(review),str(execution),review.get("verdict","reviewed")))
        # Only store concise, review-derived knowledge. It remains marked as AI-suggested.
        if review.get("suggested_memory"):
            store(req.repo,"episodic", "AI-suggested; verify before reuse: "+review["suggested_memory"],task_id,.55)
        # Preference data is logged only when there is a meaningful candidate/review outcome.
        with connect() as con:
            con.execute("INSERT INTO preferences(task_id,chosen,rejected,rationale) VALUES(?,?,?,?)",(task_id,code,None,review.get("summary","")))
        return {"task_id":task_id,"memories_used":memories_found,"generated_code":code,"execution":execution,"review":review}
    except ProviderError as e:
        raise HTTPException(status_code=502,detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Task failed: {e}")

@app.post("/api/memories")
def add_memory(payload: dict):
    repo=str(payload.get("repo","demo-repo"))[:120]
    content=str(payload.get("content",""))[:5000]
    kind=str(payload.get("kind","semantic"))
    if not content.strip(): raise HTTPException(400,"content is required")
    if kind not in {"episodic","semantic","procedural"}: raise HTTPException(400,"invalid memory kind")
    mid=store(repo,kind,content,None,float(payload.get("confidence",.7)))
    return {"id":mid,"status":"stored"}
