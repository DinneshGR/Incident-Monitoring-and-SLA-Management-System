
ERROR_THRESHOLD = 3
WARNING_THRESHOLD = 5


def classify_severity(
    level,
    message,
    occurrence_count,
    eventid=None,
    detection_type=None
):

    level = str(level).upper()
    message = str(message).lower()
    eventid = str(eventid or "").upper()

    critical_patterns = [
        "database connection failed",
        "service unavailable",
        "kernel panic",
        "fatal error",
        "critical failure"
    ]

    if any(pattern in message for pattern in critical_patterns):
        return "P1"

    if level in ("ERROR", "FATAL", "CRITICAL"):

        if occurrence_count >= ERROR_THRESHOLD:
            return "P2"

        return "P3"

    if level in ("WARNING", "WARN"):

        # Repeated unknown base-file warnings
        if "unknown base file" in message:
            if occurrence_count >= WARNING_THRESHOLD:
                return "P2"

        # Recognized isolated instance power-state mismatch
        if eventid == "E43":
            return "P3"

        # Other repeated warnings
        if occurrence_count >= WARNING_THRESHOLD:
            return "P3"

    return None
