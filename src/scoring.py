def load_ports(path):
    with open(path) as f:
        return {int(line) for line in f if line.strip()}


def keep_port(port):
    return port <= 32767


def score(reported, truth):
    reported = {p for p in reported if keep_port(p)}
    found = reported & truth
    missed = truth - reported
    extra = reported - truth
    recall = len(found) / len(truth)
    precision = len(found) / len(reported) if reported else 0.0
    return {
        "found": sorted(found),
        "missed": sorted(missed),
        "extra": sorted(extra),
        "recall": round(recall, 3),
        "precision": round(precision, 3),
    }


if __name__ == "__main__":
    truth = load_ports("eval/ground_truth.txt")
    print(score({22, 80, 23, 9999, 36639}, truth))
