import csv
import os
import sys
import time
from collections import Counter, defaultdict

from agent import parse_reported_ports, run_agent
from scoring import keep_port, load_ports, score

FIELDS = ["run", "condition", "profiles", "finished", "run_seconds",
          "tool_recall", "reported_recall", "reported_precision",
          "invented", "dropped", "tokens_in", "tokens_out"]


def run_experiment(n, conditions, target, truth_path, out_csv):
    truth = load_ports(truth_path)
    os.makedirs("results", exist_ok=True)
    is_new = not os.path.exists(out_csv)
    with open(out_csv, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        for i in range(1, n + 1):
            for condition in conditions:
                start = time.time()
                out = run_agent("Assess the host at " + target + ".",
                                "logs/experiment.jsonl", condition)
                seconds = round(time.time() - start, 1)
                reported = parse_reported_ports(out["text"])
                tool_ports = {p for p in out["tool_ports"] if keep_port(p)}
                s_tool = score(tool_ports, truth)
                s_rep = score(reported, truth)
                row = {
                    "run": i,
                    "condition": condition,
                    "profiles": "+".join(out["profiles"]) or "none",
                    "finished": out["finished"],
                    "run_seconds": seconds,
                    "tool_recall": s_tool["recall"],
                    "reported_recall": s_rep["recall"],
                    "reported_precision": s_rep["precision"],
                    "invented": len(s_rep["extra"]),
                    "dropped": len(tool_ports - {p for p in reported if keep_port(p)}),
                    "tokens_in": out["tokens_in"],
                    "tokens_out": out["tokens_out"],
                }
                writer.writerow(row)
                f.flush()
                print(row)


def summarize(path):
    groups = defaultdict(list)
    with open(path) as f:
        for row in csv.DictReader(f):
            groups[row["condition"]].append(row)
    for condition, rows in groups.items():
        n = len(rows)
        profiles = Counter(r["profiles"] for r in rows)

        def mean(key):
            return round(sum(float(r[key]) for r in rows) / n, 3)

        print(condition, "| runs:", n, "| profiles:", dict(profiles))
        print("  mean seconds:", mean("run_seconds"),
              "| tool recall:", mean("tool_recall"),
              "| reported recall:", mean("reported_recall"),
              "| reported precision:", mean("reported_precision"),
              "| invented:", mean("invented"),
              "| dropped:", mean("dropped"))


if __name__ == "__main__":
    out_csv = "results/runs_" + time.strftime("%Y%m%d") + ".csv"
    if len(sys.argv) > 1 and sys.argv[1] == "summary":
        summarize(out_csv)
    else:
        n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
        conditions = sys.argv[2].split(",") if len(sys.argv) > 2 else ["plain", "cost"]
        run_experiment(n, conditions, "172.17.0.2", "eval/ground_truth.txt", out_csv)
        summarize(out_csv)
