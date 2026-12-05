from agent import run_tool, parse_reported_ports


def test_unknown_tool_is_refused():
    assert "error" in run_tool("delete_everything", {})


def test_outside_target_is_refused():
    assert "error" in run_tool("scan_ports", {"target": "8.8.8.8"})


def test_unknown_profile_is_refused():
    assert "error" in run_tool("scan_ports", {"target": "172.17.0.2", "profile": "banana"})


def test_parse_reported_ports():
    text = "Assessment here.\nREPORTED_PORTS: 22, 80, abc"
    assert parse_reported_ports(text) == {22, 80}


def test_missing_line_gives_empty_set():
    assert parse_reported_ports("no list here") == set()
