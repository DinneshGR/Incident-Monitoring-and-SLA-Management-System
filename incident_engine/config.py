
# Detection settings
# These are demonstration thresholds, not production SLA policies.

ERROR_THRESHOLD = 5
WARNING_THRESHOLD = 10

# Rolling time window in minutes
DETECTION_WINDOW_MINUTES = 5

# Number of matching events needed for repeated-event detection
CRITICAL_THRESHOLD = 3

# Severity priorities
SEVERITY_PRIORITY = {
    "P1": 1,
    "P2": 2,
    "P3": 3,
    "P4": 4
}

# Initial critical failure indicators.
# Refine these after reviewing actual OpenStack EventTemplates.
CRITICAL_KEYWORDS = [
    "service unavailable",
    "connection refused",
    "database connection failed",
    "out of memory",
    "service crashed",
    "fatal error"
]
