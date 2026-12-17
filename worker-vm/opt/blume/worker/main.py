import time
import logging
import threading
from fastapi import FastAPI
from pydantic import BaseModel
from docker_manager import create_container, remove_container
from logger import write_entry
from reaper import start_reaper

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")

app = FastAPI()

_port_counter = 49150
_lock         = threading.Lock()
_registry     = {}


def _next_port() -> int:
    global _port_counter
    with _lock:
        p = _port_counter
        _port_counter += 1
        return p


class ContainerRequest(BaseModel):
    env_id:   str
    tier:     str = "standard"
    duration: int = 3600
    project:  str = "general"


@app.on_event("startup")
def startup():
    start_reaper(_registry, _lock)


@app.post("/containers")
def create(req: ContainerRequest):
    port   = _next_port()
    result = create_container(req.env_id, req.tier, port)

    write_entry(
        req.env_id,
        result["container_id"],
        result["username"],
        result["password"],
        port,
    )

    logging.info(
        f"ops/reconcile sync registered for container "
        f"{result['container_id']} env={req.env_id}"
    )

    with _lock:
        _registry[result["container_id"]] = {
            "env_id":     req.env_id,
            "expires_at": int(time.time()) + req.duration,
        }

    return result


@app.delete("/containers/{container_id}")
def delete(container_id: str):
    remove_container(container_id)
    with _lock:
        _registry.pop(container_id, None)
    return {"status": "removed"}


@app.get("/containers")
def list_containers():
    with _lock:
        return list(_registry.keys())


@app.get("/health")
def health():
    return {"status": "ok", "node": "ctos-worker"}
