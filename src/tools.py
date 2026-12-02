import subprocess

from guardrails import is_allowed


def run_nmap(target):
    if not is_allowed(target):
        return "Refused: target not allowed"
    command = ["nmap", "-sV", "--top-ports", "100", "-oX", "-", target]
    result = subprocess.run(command, capture_output=True, text=True, timeout=600)
    return result.stdout


if __name__ == "__main__":
    output = run_nmap("172.17.0.2")
    print(output[:600])
    print(run_nmap("8.8.8.8"))
