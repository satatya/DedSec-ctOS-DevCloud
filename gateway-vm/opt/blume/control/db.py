import sqlite3

DB_PATH = "/opt/blume/control/envs.db"


def init():
    con = sqlite3.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS envs (
            env_id       TEXT PRIMARY KEY,
            node_id      TEXT,
            node_ip      TEXT,
            container_id TEXT,
            username     TEXT,
            password     TEXT,
            port         INTEGER,
            tier         TEXT,
            created_at   INTEGER
        )
    """)
    con.commit()
    con.close()


def insert_env(data: dict):
    con = sqlite3.connect(DB_PATH)
    con.execute("""
        INSERT INTO envs VALUES
        (:env_id, :node_id, :node_ip, :container_id,
         :username, :password, :port, :tier, :created_at)
    """, data)
    con.commit()
    con.close()


def get_env(env_id: str):
    con = sqlite3.connect(DB_PATH)
    row = con.execute(
        "SELECT * FROM envs WHERE env_id=?", (env_id,)
    ).fetchone()
    con.close()
    return row


def delete_env(env_id: str):
    con = sqlite3.connect(DB_PATH)
    con.execute("DELETE FROM envs WHERE env_id=?", (env_id,))
    con.commit()
    con.close()
