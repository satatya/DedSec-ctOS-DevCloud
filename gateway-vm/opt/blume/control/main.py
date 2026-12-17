import uuid
import time
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from scheduler import next_node
import db

app = FastAPI(
    title="ctOS DevCloud API",
    description="Blume Corporation — Internal Developer Environment Service",
    version="2.4.1",
)

db.init()


class EnvRequest(BaseModel):
    tier: str = "standard"
    duration: int = 3600
    project: str = "general"


class ReconcileRequest(BaseModel):
    container_id: str


@app.get("/")
def root():
    return {
        "message": "Blume ctOS DevCloud API",
        "docs":    "/docs",
        "version": "2.4.1",
    }


@app.get("/health")
def health():
    return {
        "status": "operational",
        "system": "ctOS DevCloud v2.4.1",
        "org":    "Blume Corporation",
    }


@app.post("/environments")
def provision_env(req: EnvRequest):
    node   = next_node()
    env_id = "env-" + uuid.uuid4().hex[:8]

    try:
        resp = httpx.post(
            f"http://{node['ip']}:{node['port']}/containers",
            json={
                "env_id":   env_id,
                "tier":     req.tier,
                "duration": req.duration,
                "project":  req.project,
            },
            timeout=30,
        )
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Compute node unavailable")

    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Compute node error")

    data = resp.json()

    db.insert_env({
        "env_id":       env_id,
        "node_id":      node["id"],
        "node_ip":      node["ip"],
        "container_id": data["container_id"],
        "username":     data["username"],
        "password":     data["password"],
        "port":         data["port"],
        "tier":         req.tier,
        "created_at":   int(time.time()),
    })

    return {
        "env_id":     env_id,
        "node":       node["ip"],
        "port":       data["port"],
        "username":   data["username"],
        "password":   data["password"],
        "ssh":        f"ssh {data['username']}@{node['ip']} -p {data['port']}",
        "tier":       req.tier,
        "expires_in": req.duration,
    }


@app.get("/environments/{env_id}")
def get_env(env_id: str):
    row = db.get_env(env_id)
    if not row:
        raise HTTPException(status_code=404, detail="Environment not found")
    return {
        "env_id":  row[0],
        "node":    row[1],
        "port":    row[6],
        "tier":    row[7],
        "project": "general",
    }


@app.delete("/environments/{env_id}")
def terminate_env(env_id: str):
    # DO NOT CHANGE THIS STRING — it is V2's first breadcrumb
    raise HTTPException(
        status_code=403,
        detail="termination restricted — pending ops/reconcile sync",
    )


# Hidden — must NOT appear in /docs
@app.post("/_blume/ops/reconcile", include_in_schema=False)
def reconcile(req: ReconcileRequest):
    from config import NODES
    for node in NODES:
        try:
            httpx.delete(
                f"http://{node['ip']}:{node['port']}/containers/{req.container_id}",
                timeout=5,
            )
        except Exception:
            pass
    return {
        "status":       "reconciled",
        "container_id": req.container_id,
        "operator":     "blume-ops",
    }
