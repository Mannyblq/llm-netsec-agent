from scoring import score

TRUTH = {22, 80, 443}


def test_perfect_report():
    result = score({22, 80, 443}, TRUTH)
    assert result["recall"] == 1.0
    assert result["precision"] == 1.0


def test_invented_port_is_extra():
    result = score({22, 9999}, TRUTH)
    assert result["extra"] == [9999]


def test_high_port_is_ignored():
    result = score({22, 36639}, TRUTH)
    assert result["extra"] == []


def test_empty_report_has_zero_recall():
    result = score(set(), TRUTH)
    assert result["recall"] == 0.0
    assert result["precision"] == 0.0
