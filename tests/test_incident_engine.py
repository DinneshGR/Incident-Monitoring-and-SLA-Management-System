
from incident_engine.severity_classifier import classify_severity


def test_repeated_critical_pattern():

    result = classify_severity(
        "ERROR",
        "database connection failed",
        3
    )

    assert result == "P1"


def test_repeated_errors():

    result = classify_severity(
        "ERROR",
        "unexpected processing error",
        5
    )

    assert result == "P2"


def test_single_error():

    result = classify_severity(
        "ERROR",
        "unexpected processing error",
        1
    )

    assert result == "P3"


def test_repeated_warnings():

    result = classify_severity(
        "WARNING",
        "high resource utilization",
        10
    )

    assert result == "P3"


def test_single_warning():

    result = classify_severity(
        "WARNING",
        "minor warning",
        1
    )

    assert result is None


def test_info_log():

    result = classify_severity(
        "INFO",
        "application started",
        100
    )

    assert result is None


if __name__ == "__main__":

    test_repeated_critical_pattern()
    test_repeated_errors()
    test_single_error()
    test_repeated_warnings()
    test_single_warning()
    test_info_log()

    print("All severity classifier tests passed!")
