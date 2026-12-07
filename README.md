# llm-netsec-agent

A small defensive LLM agent that scans an isolated lab network, writes a short security assessment, and is evaluated against a ground truth measured from inside the target.

**Lab use only.** The agent can only scan one host, enforced in code, and only inside a private lab network. Never point it at systems you do not own or have permission to test.

## What it does

1. The model is given one tool, `scan_ports`, with three Nmap profiles: `quick` (top 100 ports), `standard` (top 1000), `full` (all ports).
2. The model chooses a profile; the code runs it. A guardrail in `src/guardrails.py` refuses any target outside `172.17.0.0/24` (and the bridge address), whatever the model asks.
3. The model reads the structured results and writes an assessment ending in a machine-readable list of reported ports.
4. `src/scoring.py` compares that list with the ground truth.

## Method

- **Target:** a Metasploitable 2 Docker container (`tleemcjr/metasploitable2`) on the Docker bridge network, scanned from a Kali VM. No ports are published to the host network.
- **Ground truth:** listening TCP ports measured from inside the container with `netstat -tln`, taken at the start of each session (the container's state changed once between sessions: port 80 stopped listening, so a fixed list went stale). Ports above 32767 are excluded because the container opens one random high port per start.
- **Model:** claude-haiku-5-5 via the Anthropic API, maximum 6 steps per run.
- **Conditions:** `plain` (tool description without timings), `cost` (description includes approximate scan times), `coverage` (plain description, plus a system-prompt sentence saying the goal is to find every open port).
- **Metrics:** recall of the report against the ground truth, precision, ports invented, ports the tool returned but the report dropped, profile chosen, run time, tokens.

## Results (21 ground-truth ports)

Fixed scans, 3 repetitions in one session:

| Profile | Time | Ports found | Missed |
|---|---|---|---|
| quick | about 37 s (one 158 s outlier) | 13 of 21 | 512, 1099, 1524, 3632, 6667, 6697, 8180, 8787 |
| standard | about 154 s | 18 of 21 | 3632, 6697, 8787 |
| full | about 158 s | 21 of 21 | none |

Agent runs, 5 per condition per batch:

| Condition | Profile chosen | Mean recall of report | Invented ports |
|---|---|---|---|
| plain (2 batches, 10 runs) | standard, 10 of 10 | 0.857 | 0 |
| cost (1 batch, 5 runs) | standard, 5 of 5 | 0.857 | 0 |
| coverage (1 batch, 5 runs) | full, 5 of 5 | 1.0 | 0 |

## Findings

- Telling the model the scan times did not change its choice. It chose `standard` in every plain and cost run.
- `standard` was a poor choice here: it takes about as long as `full` but misses three real services (3632, 6697, 8787).
- Adding one sentence about the goal to the system prompt moved the choice to `full` in 5 of 5 runs, so the model follows a stated goal but did not weigh coverage on its own.
- In all clean runs the report listed exactly the ports the tool returned: nothing invented, nothing dropped.
- Most of the vulnerability detail in the reports (for example, known backdoors in specific versions) comes from the model's background knowledge, not from the scan output, which only gives service versions.

## Limitations

- One target, one model, one prompt wording, five runs per condition per batch.
- On this target `full` is nearly as fast as `standard`, so the cost-versus-coverage trade-off was never really tested.
- The coverage sentence combines a goal and a priority, so the two effects are not separated.
- Only the port lists were scored; the claims in the written assessment were not audited.
- The first experiment batch was discarded: output was truncated at 1500 tokens and two runs were wrongly recorded as finished (see `eval/METHODOLOGY.md`; archived in `results/`).

## Repository layout

- `src/guardrails.py`: target allowlist
- `src/tools.py`: Nmap profiles, XML parsing, timing
- `src/scoring.py`: recall and precision against the ground truth
- `src/agent.py`: the tool-calling loop and the conditions
- `src/run_baselines.py`, `src/run_experiment.py`: experiments
- `tests/`: automated tests (guardrails, scoring, agent tools)
- `eval/`: ground truth files and methodology notes
- `results/`: CSV results

## Reproducing

Set up a Kali VM with Docker, start the container (`docker run -dit --name ms2 tleemcjr/metasploitable2:latest sh -c "/bin/services.sh && bash"`), create a virtual environment, install `anthropic` and `pytest`, and put `ANTHROPIC_API_KEY` in your environment (never in the repository). Re-measure `eval/ground_truth.txt` before each session. Then run `pytest`, `python3 src/run_baselines.py 3`, and `python3 src/run_experiment.py 5 plain,coverage`.

## Process note

I built this while learning Python, with guidance from an AI assistant (Claude). I can explain every file in the repository.
