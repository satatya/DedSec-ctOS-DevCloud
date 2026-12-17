import itertools
from config import NODES

_cycle = itertools.cycle(NODES)


def next_node():
    """Return next worker node via round-robin."""
    return next(_cycle)
