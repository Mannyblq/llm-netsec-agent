# Read the ground-truth ports and keep only those <= 32767.

def keep_port(port):
    return port <= 32767

with open("eval/ground_truth_all.txt") as f:
    for line in f:
        port = int(line)
        if keep_port(port):
            print(port)
