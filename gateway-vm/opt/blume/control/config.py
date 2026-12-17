# Blume internal compute node registry
NODES = [
    {"id": "ctos-node-1", "ip": "192.168.100.2", "port": 8001},
    {"id": "ctos-node-2", "ip": "192.168.100.3", "port": 8001},
]

# Environment tiers — resource sizing is the documented purpose
ENV_TIERS = {
    "standard":   {"cpu": 1, "ram": "512m"},
    "developer":  {"cpu": 2, "ram": "1g"},
    "ctos-admin": {"cpu": 4, "ram": "2g"},
}

ENV_TTL_SECONDS  = 3600
PORT_RANGE_START = 49150
PORT_RANGE_END   = 49300
