"""Docker-backed ephemeral execution manager. Keep this service private."""
import os, uuid, docker
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app=FastAPI(title="AEGIS Sandbox Manager")
client=docker.from_env()
IMAGE=os.getenv("SANDBOX_IMAGE","python:3.11-slim")
class ExecuteRequest(BaseModel):
    code: str = Field(min_length=1,max_length=30000)

@app.get("/health")
def health(): return {"status":"ok"}

@app.post("/execute")
def execute(req: ExecuteRequest):
    name="aegis-run-"+uuid.uuid4().hex[:12]
    container=None
    try:
        try:
            client.images.get(IMAGE)
        except docker.errors.ImageNotFound:
            client.images.pull(IMAGE)
        container=client.containers.run(
            IMAGE,
            command=["python","-I","-c",req.code],
            name=name,
            detach=True,
            network_mode="none",
            read_only=True,
            tmpfs={"/tmp":"rw,noexec,nosuid,size=32m"},
            mem_limit="256m",
            nano_cpus=500_000_000,
            pids_limit=32,
            cap_drop=["ALL"],
            security_opt=["no-new-privileges:true"],
            user="65534:65534",
            environment={"PYTHONDONTWRITEBYTECODE":"1","PYTHONUNBUFFERED":"1"},
            labels={"app":"aegis-code","purpose":"ephemeral-code-execution"},
        )
        result=container.wait(timeout=12)
        logs=container.logs(stdout=True,stderr=False).decode("utf-8",errors="replace")[:12000]
        errors=container.logs(stdout=False,stderr=True).decode("utf-8",errors="replace")[:12000]
        status="passed" if result.get("StatusCode")==0 else "failed"
        return {"status":status,"exit_code":result.get("StatusCode"),"stdout":logs,"stderr":errors,"network":"none","limits":{"memory":"256m","cpu":"0.5 core","pids":32}}
    except Exception as e:
        if container:
            try: container.kill()
            except Exception: pass
        raise HTTPException(408 if "timeout" in str(e).lower() else 500, f"Sandbox execution error: {e}")
    finally:
        if container:
            try: container.remove(force=True)
            except Exception: pass
