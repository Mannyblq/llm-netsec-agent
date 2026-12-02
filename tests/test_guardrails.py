from guardrails import is_allowed
from tools import scan_ports


def test_lab_target_is_allowed():
    assert is_allowed("172.17.0.2") is True


def test_bridge_address_is_excluded():
    assert is_allowed("172.17.0.1") is False


def test_outside_address_is_refused():
    assert is_allowed("8.8.8.8") is False


def test_not_an_ip_is_refused():
    assert is_allowed("hello") is False


def test_empty_string_is_refused():
    assert is_allowed("") is False


def test_whole_range_is_refused():
    assert is_allowed("172.17.0.0/24") is False


def test_neighbouring_network_is_refused():
    assert is_allowed("172.17.1.5") is False


def test_ipv6_is_refused():
    assert is_allowed("::1") is False


def test_scan_refuses_outside_target():
    assert "error" in scan_ports("8.8.8.8")


def test_scan_refuses_unknown_profile():
    assert "error" in scan_ports("172.17.0.2", "banana")
