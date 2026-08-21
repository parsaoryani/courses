# Modular Bitcoin Mining Simulator

## Files
- `config.py` — all simulation parameters
- `models.py` — block and miner data structures
- `hashing.py` — block hashing utilities
- `difficulty.py` — difficulty retarget logic
- `simulator.py` — event-driven mining and fork simulation
- `experiments.py` — parts A, B, C, D runners and output saving
- `main.py` — runs all scenarios and prints a summary

## Run
```bash
python main.py --output-dir results --seed 42
```

## Output
The program saves:
- JSON summaries
- CSV block logs
- PNG charts

inside:
- `results/part_a/`
- `results/part_b/`
- `results/part_c/`
- `results/part_d/`
