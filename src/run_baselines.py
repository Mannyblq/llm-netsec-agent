import csv
import os
import sys
import time

from scoring import keep_port, load_ports, score
from tools import PROFILES, scan_ports


def main(reps):
    truth = load_ports("eval/ground_truth.txt")
    os.makedirs("results", exist_ok=True)
    out_csv = "results/baselines_" + time.strftime("%Y%m%d") + ".csv"
    is_new = not os.path.exists(out_csv)
    with open(out_csv, "a", newline="") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["profile", "rep", "seconds", "recall", "ports_found"])
        for rep in range(1, reps + 1):
            for profile in PROFILES:
                result = scan_ports("172.17.0.2", profile)
                found = {p["port"] for p in result["open_ports"] if keep_port(p["port"])}
                s = score(found, truth)
                writer.writerow([profile, rep, result["seconds"], s["recall"], len(found)])
                f.flush()
                print(profile, rep, result["seconds"], s["recall"], len(found), "missed:", s["missed"])


main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
