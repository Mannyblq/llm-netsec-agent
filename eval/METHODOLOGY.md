# Ground truth methodology

- Target: Metasploitable 2 Docker container (tleemcjr/metasploitable2), scanned from a Kali VM on the Docker bridge network.
- Ground truth: listening TCP ports measured from inside the container with `netstat -tln`.
- Exclusion: TCP ports above 32767 are excluded. The container opens one random high port each time it starts, so including it would make results differ between restarts.
- Limitation: any genuine service above port 32767 would also be ignored. The reason this is acceptable here is that the target's intended services all use lower ports.
- Raw (unfiltered) lists are kept in ground_truth_all.txt and nmap_full_ports.txt.

## Update: ground truth is measured per session

On 2026-12-05 the container's state differed from the first measurement: port 80 was no longer listening after a restart (22 ports became 21). The ground truth is therefore measured from inside the container at the start of each experiment session and saved with that session's results. The first measurement is kept as `ground_truth_session1.txt`. Baseline scans are re-run in the same session as the agent runs so that comparisons use the same state.

## Harness bug found: truncated outputs

The first experiment batch used max_tokens=1500. Two plain-condition runs were cut off mid-report (tokens_out 1578), one before the REPORTED_PORTS line, and were wrongly recorded as finished. Fix: max_tokens=4000, and finished is true only when stop_reason is end_turn. The first batch is archived as results/archive_truncation_bug.csv and is not used in comparisons. The cost description also said quick takes about 15 seconds; later baselines measured about 37 seconds (one outlier at 158 seconds), so it now says about 40.
