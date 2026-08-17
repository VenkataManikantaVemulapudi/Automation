"""
defaults.py

Default values for all automation commands.
"""


DEFAULTS = {

    # ==========================================================
    # Session
    # ==========================================================

    "os": "all",

    # ==========================================================
    # Throughput
    # ==========================================================

    "duration": 1,
    "traffic_type": "tcp",
    "traffic_direction": "dl",
    "rate": 10,
    "packet_size": 1500,
    "load_type": "per-client",
    "increment_capacity": None,

    # ==========================================================
    # Execution
    # ==========================================================

    "repeat": 1,
}