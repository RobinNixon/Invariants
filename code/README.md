# Temporal Invariants: Code Documentation

## Overview

This directory contains all experimental code for the Temporal Invariants investigation. The code is organized by experimental phase.

## Requirements

```
Python 3.10+
numpy>=1.24.0
matplotlib>=3.7.0
scipy>=1.10.0
```

## Installation

```bash
pip install -r requirements.txt
```

## File Descriptions

### Core Framework

**`temporal_invariants.py`**
Main experimental framework containing:
- `Substrate1D`: Base class for 1D cellular automata
- `SubstrateLife`: Conway's Game of Life implementation
- `StickyEngine`: Temporal confirmation filter implementation
- Metric computation functions (compression, activity, density)
- Baseline characterization experiments

### Phase A: Baseline Characterization

**`glider_interaction_test.py`**
- Rule 110 glider collision analysis
- Spacetime diagram generation
- Collision purification measurement

**`rule54_anomaly.py`**
- Rule 54 resonance investigation
- Period-2 structure analysis
- Non-monotonic activity measurement

### Phase B: Hypothesis Testing

**`phase_b_closure.py`**
- Closure hypothesis test
- Structure enumeration
- Survival rate measurement

**`hypothesis_refinement.py`**
- Mass-rate classification
- Phase-type analysis
- Model accuracy calculation

### Phase C: Critical Period

**`phase_c_critical_period.py`**
- Oscillator period sweep
- Period/depth ratio analysis
- Survival threshold search

**`phase_c_analysis.py`**
- Basin of attraction analysis
- Oscillator vs glider comparison
- Limit cycle characterization

### Phase D: Glider Rescue

**`phase_d_fast.py`**
- Streamlined glider rescue experiment
- Outcome classification (ALIVE/CAPTURED/ERASED)
- Rescue field effect measurement

## Usage

### Run Baseline Characterization
```bash
python temporal_invariants.py
```

### Run Closure Hypothesis Test
```bash
python phase_b_closure.py
```

### Run Critical Period Investigation
```bash
python phase_c_critical_period.py
```

### Run Glider Rescue Experiment
```bash
python phase_d_fast.py
```

## Output Files

Each script generates:
- PNG figures saved to current directory
- JSON data files with raw results
- Console output with summary statistics

## Key Classes

### Substrate1D

Base class for 1D elementary cellular automata.

```python
class Substrate1D:
    def __init__(self, rule_number, width):
        """Initialize CA with rule number (0-255) and grid width."""

    def step(self):
        """Advance one timestep."""

    def get_state(self):
        """Return current state array."""

    def set_state(self, state):
        """Set state from array."""
```

### SubstrateLife

Conway's Game of Life implementation.

```python
class SubstrateLife:
    def __init__(self, height, width):
        """Initialize Life grid."""

    def step(self):
        """Advance one generation."""

    def get_state(self):
        """Return current state array."""

    def set_state(self, state):
        """Set state from array."""
```

### StickyEngine

Temporal confirmation filter wrapper.

```python
class StickyEngine:
    def __init__(self, substrate, depth=1):
        """Wrap substrate with sticky dynamics at given depth."""

    def step(self):
        """Advance one sticky timestep."""

    def reset(self, seed=42):
        """Reset confirmation counters and RNG."""
```

## Reproducibility

All experiments use:
- Explicit random seeds (base: 42)
- Fixed grid sizes and timesteps
- Deterministic initialization

See `verification/seeds.json` for complete seed list.

## License

MIT License - See parent directory for details.
