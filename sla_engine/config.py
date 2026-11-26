
# SLA monitoring configuration

# How often the monitoring engine should run
MONITOR_INTERVAL_SECONDS = 60

# Escalation levels
# These are demonstration thresholds measured
# from the first detected SLA breach.

ESCALATION_LEVELS = {
    1: 0,    # Immediate escalation on breach
    2: 15,   # 15 minutes after breach
    3: 30    # 30 minutes after breach
}

# Demonstration severity policies
SLA_POLICIES = {
    "P1": {
        "response_minutes": 5,
        "resolution_minutes": 60
    },
    "P2": {
        "response_minutes": 15,
        "resolution_minutes": 240
    },
    "P3": {
        "response_minutes": 60,
        "resolution_minutes": 480
    },
    "P4": {
        "response_minutes": 240,
        "resolution_minutes": 1440
    }
}
