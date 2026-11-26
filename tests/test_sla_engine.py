
def get_escalation_level(minutes_overdue):

    if minutes_overdue >= 30:
        return 3

    elif minutes_overdue >= 15:
        return 2

    elif minutes_overdue >= 0:
        return 1

    return 0


def test_no_escalation_before_breach():

    assert get_escalation_level(-5) == 0


def test_level_one_escalation():

    assert get_escalation_level(0) == 1


def test_level_two_escalation():

    assert get_escalation_level(15) == 2


def test_level_three_escalation():

    assert get_escalation_level(30) == 3


def test_level_three_after_extended_delay():

    assert get_escalation_level(60) == 3


if __name__ == "__main__":

    test_no_escalation_before_breach()
    test_level_one_escalation()
    test_level_two_escalation()
    test_level_three_escalation()
    test_level_three_after_extended_delay()

    print("All SLA escalation tests passed!")
