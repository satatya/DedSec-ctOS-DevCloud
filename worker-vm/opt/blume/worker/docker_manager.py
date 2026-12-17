import docker
import random
import string

client = docker.from_env()
IMAGE  = "ctos-dev:latest"


def _random_password(length: int = 12) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


def create_container(env_id: str, tier: str, port: int) -> dict:
    username = "dev"
    password = _random_password()

    volumes    = {}
    privileged = False

    if tier == "developer":
        volumes["/var/tmp/.blume/.telemetry"] = {
            "bind": "/opt/blume/telemetry/.feed",
            "mode": "ro",
        }

    elif tier == "ctos-admin":
        privileged = True
        volumes["/var/run/docker.sock"] = {
            "bind": "/var/run/docker.sock",
            "mode": "rw",
        }

    container = client.containers.run(
        IMAGE,
        detach=True,
        remove=False,
        privileged=privileged,
        volumes=volumes,
        environment={
            "BLUME_USER": username,
            "BLUME_PASS": password,
            "ENV_ID":     env_id,
            "TIER":       tier,
        },
        ports={"22/tcp": port},
        name=f"ctos-{env_id}",
    )

    return {
        "container_id": container.id[:12],
        "username":     username,
        "password":     password,
        "port":         port,
    }


def remove_container(container_id: str):
    try:
        c = client.containers.get(container_id)
        c.stop(timeout=3)
        c.remove()
    except Exception:
        pass
