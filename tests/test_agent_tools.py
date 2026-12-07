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


from agent import make_tools


def test_both_conditions_offer_the_same_profiles():
    assert make_tools("plain")[0]["input_schema"] == make_tools("cost")[0]["input_schema"]


def test_conditions_differ_only_in_description():
    assert make_tools("plain")[0]["description"] != make_tools("cost")[0]["description"]


from agent import system_for


def test_coverage_condition_changes_system_prompt_not_tool():
    assert make_tools("coverage") == make_tools("plain")
    assert system_for("coverage") != system_for("plain")


def test_other_conditions_share_the_base_prompt():
    assert system_for("plain") == system_for("cost")
