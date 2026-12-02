import json
import subprocess
import time
import xml.etree.ElementTree as ET

from guardrails import is_allowed

PROFILES = {
    "quick": ["--top-ports", "100"],
    "standard": ["--top-ports", "1000"],
    "full": ["-p-"],
}


def run_nmap(target, profile="quick"):
    if not is_allowed(target):
        return "Refused: target not allowed"
    if profile not in PROFILES:
        return "Refused: unknown profile"
    command = ["nmap", "-sV"] + PROFILES[profile] + ["-oX", "-", target]
    result = subprocess.run(command, capture_output=True, text=True, timeout=900)
    return result.stdout


def parse_open_ports(xml_text):
    root = ET.fromstring(xml_text)
    ports = []
    for port in root.iter("port"):
        state = port.find("state").get("state")
        if state != "open":
            continue
        service = port.find("service")
        if service is None:
            service = ET.Element("service")
        ports.append({
            "port": int(port.get("portid")),
            "protocol": port.get("protocol"),
            "service": service.get("name", ""),
            "product": service.get("product", ""),
            "version": service.get("version", ""),
        })
    return ports


def scan_ports(target, profile="quick"):
    start = time.time()
    output = run_nmap(target, profile)
    if output.startswith("Refused"):
        return {"error": output}
    seconds = round(time.time() - start, 1)
    return {
        "target": target,
        "profile": profile,
        "seconds": seconds,
        "open_ports": parse_open_ports(output),
    }


if __name__ == "__main__":
    for name in PROFILES:
        result = scan_ports("172.17.0.2", name)
        print(name, "->", len(result["open_ports"]), "ports in", result["seconds"], "seconds")
    print(scan_ports("172.17.0.2", "banana"))
    print(scan_ports("8.8.8.8"))
