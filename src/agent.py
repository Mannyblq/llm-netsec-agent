import json
import os
import sys

import anthropic

from tools import PROFILES, scan_ports

MODEL = "claude-haiku-5-5"
MAX_STEPS = 6

SYSTEM = (
    "You are a defensive network security analyst working in an isolated lab. "
    "Use the scan_ports tool to assess the target, then write a short assessment "
    "of the open ports and services you found and any that look risky. "
    "Only report what the scan results show. "
    "End with a final line in exactly this form: "
    "REPORTED_PORTS: followed by a comma-separated list of the open port numbers you report."
)

DESCRIPTIONS = {
    "plain": (
        "Scan one host in the lab with Nmap and return its open TCP ports "
        "with service names and versions. Profiles: quick (top 100 ports), "
        "standard (top 1000 ports), full (all ports)."
    ),
    "cost": (
        "Scan one host in the lab with Nmap and return its open TCP ports "
        "with service names and versions. Profiles: quick (top 100 ports, "
        "about 40 seconds), standard (top 1000 ports, about 155 seconds), "
        "full (all 65535 ports, about 160 seconds). Scan time depends on the "
        "services found, not only on the number of ports checked."
    ),
}


DESCRIPTIONS["coverage"] = DESCRIPTIONS["plain"]
COVERAGE_NOTE = (
    " Your goal is to find every open TCP port on the target. "
    "Missing an open port is worse than a slower scan."
)


def system_for(condition):
    if condition == "coverage":
        return SYSTEM + COVERAGE_NOTE
    return SYSTEM


def make_tools(condition):
    return [
        {
            "name": "scan_ports",
            "description": DESCRIPTIONS[condition],
            "input_schema": {
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "IP address of the host to scan"},
                    "profile": {"type": "string", "enum": list(PROFILES)},
                },
                "required": ["target"],
            },
        }
    ]


def run_tool(name, tool_input):
    if name != "scan_ports":
        return {"error": "unknown tool"}
    target = tool_input.get("target", "")
    profile = tool_input.get("profile", "quick")
    return scan_ports(target, profile)


def parse_reported_ports(text):
    for line in reversed(text.splitlines()):
        if line.startswith("REPORTED_PORTS:"):
            parts = line.split(":", 1)[1].split(",")
            return {int(p) for p in (x.strip() for x in parts) if p.isdigit()}
    return set()


def log_event(path, event):
    with open(path, "a") as f:
        f.write(json.dumps(event) + "\n")


def run_agent(task, log_path, condition="plain"):
    client = anthropic.Anthropic()
    tools = make_tools(condition)
    messages = [{"role": "user", "content": task}]
    out = {"text": "", "profiles": [], "tool_ports": set(),
           "tokens_in": 0, "tokens_out": 0, "finished": False}
    for step in range(MAX_STEPS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=4000,
            system=system_for(condition),
            tools=tools,
            messages=messages,
        )
        out["tokens_in"] += response.usage.input_tokens
        out["tokens_out"] += response.usage.output_tokens
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            out["text"] = "".join(b.text for b in response.content if b.type == "text")
            out["finished"] = response.stop_reason == "end_turn"
            log_event(log_path, {"step": step, "condition": condition, "final": out["text"]})
            return out
        results = []
        for block in response.content:
            if block.type == "tool_use":
                result = run_tool(block.name, block.input)
                ports = [p["port"] for p in result.get("open_ports", [])]
                out["profiles"].append(block.input.get("profile", "quick"))
                out["tool_ports"].update(ports)
                log_event(log_path, {"step": step, "condition": condition,
                                     "tool": block.name, "input": block.input,
                                     "ports": ports, "seconds": result.get("seconds"),
                                     "error": result.get("error")})
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": json.dumps(result)})
        messages.append({"role": "user", "content": results})
    return out


if __name__ == "__main__":
    os.makedirs("logs", exist_ok=True)
    target = sys.argv[1] if len(sys.argv) > 1 else "172.17.0.2"
    condition = sys.argv[2] if len(sys.argv) > 2 else "plain"
    out = run_agent("Assess the host at " + target + ".", "logs/run.jsonl", condition)
    print(out["text"])
    print("Condition:", condition, "| profiles used:", out["profiles"])
    print("Reported ports:", sorted(parse_reported_ports(out["text"])))
    print("Tool ports:", sorted(out["tool_ports"]))
    print("Tokens in/out:", out["tokens_in"], out["tokens_out"])
