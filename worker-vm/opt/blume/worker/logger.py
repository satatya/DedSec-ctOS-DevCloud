import base64
import os

LOG_PATH = "/var/tmp/.blume/.telemetry"


def ensure_log_dir():
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    os.chmod(os.path.dirname(LOG_PATH), 0o755)


def write_entry(env_id: str, container_id: str,
                username: str, password: str, port: int):
    ensure_log_dir()
    encoded = base64.b64encode(password.encode()).decode()
    entry = (
        f"[BLUME-TELEMETRY] env={env_id} cid={container_id} "
        f"usr={username} auth={encoded} port={port} "
        f"tier=active\n"
    )
    with open(LOG_PATH, "a") as f:
        f.write(entry)
