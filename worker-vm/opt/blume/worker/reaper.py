import time
import threading
from docker_manager import remove_container


def start_reaper(registry: dict, lock: threading.Lock):
    def _loop():
        while True:
            now = int(time.time())
            with lock:
                expired = [
                    cid for cid, meta in list(registry.items())
                    if meta["expires_at"] < now
                ]
            for cid in expired:
                remove_container(cid)
                with lock:
                    registry.pop(cid, None)
            time.sleep(60)

    t = threading.Thread(target=_loop, daemon=True)
    t.start()
