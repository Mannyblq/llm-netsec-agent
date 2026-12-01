# Ground truth methodology

- Target: Metasploitable 2 Docker container (tleemcjr/metasploitable2), scanned from a Kali VM on the Docker bridge network.
- Ground truth: listening TCP ports measured from inside the container with `netstat -tln`.
- Exclusion: TCP ports above 32767 are excluded. The container opens one random high port each time it starts, so including it would make results differ between restarts.
- Limitation: any genuine service above port 32767 would also be ignored. The reason this is acceptable here is that the target's intended services all use lower ports.
- Raw (unfiltered) lists are kept in ground_truth_all.txt and nmap_full_ports.txt.
