# Bully vs Ring

Simulation of two leader election algorithms, compared by number of messages, convergence time and behaviour under failures.

## Run

Requires Python 3.8+ and no extra packages.

```
python main.py
```

## Files

- `network.py`: simulated network (messages, delays, crashes)
- `bully.py`: Bully algorithm
- `ring.py`: Ring algorithm
- `main.py`: demo and comparison tables
