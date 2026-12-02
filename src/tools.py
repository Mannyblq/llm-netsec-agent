import json
import subprocess
import xml.etree.ElementTree as ET

from guardrails import is_allowed


def run_nmap(target):
    if not is_allowed(target):
        return "Refused: target not allowed"
    command = ["nmap", "-sV", "--top-ports", "100", "-oX", "-", target]
    result = subprocess.run(command, capture_output=True, text=True, timeout=600)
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


def scan_ports(target):
    output = run_nmap(target)
    if output.startswith("Refused"):
        return {"error": output}
    return {"target": target, "open_ports": parse_open_ports(output)}


if __name__ == "__main__":
    result = scan_ports("172.17.0.2")
    print(json.dumps(result, indent=2)[:1500])
    print("Open ports found:", len(result["open_ports"]))
    print(scan_ports("8.8.8.8"))
