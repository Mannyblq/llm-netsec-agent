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

TOOLS = [
    {
        "name": "scan_ports",
        "description": (
            "Scan one host in the lab with Nmap and return its open TCP ports "
            "with service names and versions. Profiles: quick (top 100 ports), "
            "standard (top 1000 ports), full (all ports)."
        ),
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


def run_agent(task, log_path):
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": task}]
    for step in range(MAX_STEPS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1500,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            text = "".join(b.text for b in response.content if b.type == "text")
            log_event(log_path, {"step": step, "final": text,
                                 "tokens_in": response.usage.input_tokens,
                                 "tokens_out": response.usage.output_tokens})
            return text
        results = []
        for block in response.content:
            if block.type == "tool_use":
                result = run_tool(block.name, block.input)
                log_event(log_path, {"step": step, "tool": block.name,
                                     "input": block.input,
                                     "open_ports": len(result.get("open_ports", [])),
                                     "seconds": result.get("seconds"),
                                     "error": result.get("error")})
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": json.dumps(result)})
        messages.append({"role": "user", "content": results})
    return "Stopped: step limit reached"


if __name__ == "__main__":
    os.makedirs("logs", exist_ok=True)
    target = sys.argv[1] if len(sys.argv) > 1 else "172.17.0.2"
    answer = run_agent("Assess the host at " + target + ".", "logs/run.jsonl")
    print(answer)
    print("Reported ports:", sorted(parse_reported_ports(answer)))
