# Detailed Experimental Methods

## Overview

This document provides complete methodological details for reproducing all experiments in the Temporal Invariants investigation.

---

## 1. Temporal Confirmation Mechanism

### Algorithm: Sticky Dynamics

```
For each cell c at time t:
    1. proposed_state = CA_rule(neighborhood(c))
    2. if proposed_state != current_state[c]:
        if proposed_state == pending_state[c]:
            confirmation_counter[c] += 1
        else:
            pending_state[c] = proposed_state
            confirmation_counter[c] = 1

        if random() < 1.0 / confirmation_counter[c]:
            current_state[c] = proposed_state
            confirmation_counter[c] = 0
```

### Key Properties
- Acceptance probability: 1/counter (harmonic series)
- Expected time to acceptance at depth d: O(d log d)
- Memory: O(n) for pending states and counters

---

## 2. Substrates

### 2.1 Elementary Cellular Automata (1D)

**Rule 110:**
- Neighborhood: 3 cells (left, center, right)
- States: 2 (0, 1)
- Transition table: 01101110 (binary)
- Class: IV (Universal computation)

**Rule 54:**
- Transition table: 00110110 (binary)
- Class: IV (Anomalous, period-2 structures)

**Rule 30:**
- Transition table: 00011110 (binary)
- Class: III (Chaotic)

**Rule 184:**
- Transition table: 10111000 (binary)
- Class: II (Particle/traffic)

### 2.2 Conway's Game of Life (2D)

**Rules:**
- Birth: Dead cell with exactly 3 live neighbors becomes alive
- Survival: Live cell with 2 or 3 live neighbors stays alive
- Death: All other live cells die

**Neighborhood:** Moore (8 cells)

---

## 3. Metrics

### 3.1 Compression (bits/cell)

Uses LZ77-based compression to estimate Kolmogorov complexity.

```python
def compute_compression(state):
    # Flatten to byte array
    data = state.flatten().astype(np.uint8).tobytes()

    # Compress with zlib (LZ77)
    compressed = zlib.compress(data, level=9)

    # Compute bits per cell
    bits = len(compressed) * 8
    cells = state.size
    return bits / cells
```

**Interpretation:**
- Lower = more structured/compressible
- Higher = more random/incompressible
- Theoretical maximum: 1 bit/cell for binary state

### 3.2 Activity (fraction changing)

```python
def compute_activity(state, prev_state):
    changed = np.sum(state != prev_state)
    total = state.size
    return changed / total
```

**Interpretation:**
- 0.0 = completely static
- 0.5 = maximum change (for binary)

### 3.3 Density (fraction ON)

```python
def compute_density(state):
    return np.mean(state)
```

### 3.4 Structure Detection (template matching)

For glider detection:

```python
def best_phase_match(state, templates, center_y, center_x, search_radius=3):
    best_corr = 0.0
    for template in templates:
        for dy in range(-search_radius, search_radius+1):
            for dx in range(-search_radius, search_radius+1):
                region = extract_region(state, center_y+dy, center_x+dx, template.shape)
                corr = np.corrcoef(region.flatten(), template.flatten())[0,1]
                best_corr = max(best_corr, corr)
    return best_corr
```

### 3.5 Center of Mass

```python
def compute_com(state, region=None):
    if region:
        sub = state[region]
    else:
        sub = state

    mass = np.sum(sub)
    if mass == 0:
        return (np.nan, np.nan)

    ys, xs = np.where(sub > 0)
    return (np.mean(ys), np.mean(xs))
```

---

## 4. Phase A: Baseline Characterization

### Parameters

| Parameter | Value |
|-----------|-------|
| Grid width (1D) | 200 cells |
| Grid size (2D) | 100x100 cells |
| Depths tested | {1, 2, 4, 8, 16} |
| Timesteps | 500 |
| Random seed | 42 |
| Initial density | 50% |
| Measurement start | Step 100 (burn-in) |

### Protocol

1. Initialize random state with seed 42
2. For each depth d:
   a. Run 500 steps with sticky dynamics
   b. Discard first 100 steps (burn-in)
   c. Compute metrics on remaining 400 steps
   d. Record mean and std for each metric

### Outputs
- Compression vs depth curves
- Activity vs depth curves
- Spacetime diagrams

---

## 5. Phase B: Closure Hypothesis Test

### Parameters

| Parameter | Value |
|-----------|-------|
| Structures per 1D rule | 23 minimal |
| Life structures | 12 known |
| Depths | {1, 4, 8, 16} |
| Trials per structure | 5 |
| Timesteps | 200 |
| Padding (1D) | 30 cells |
| Padding (2D) | 20 cells |

### Structure Classification

**Closure types:**
- STILL: State unchanged after 1 step
- OSCILLATOR: Returns to initial state within 100 steps
- GLIDER: Translates (detected via COM drift)
- EXPANDING: Mass increases
- DECAYING: Mass decreases to 0

### Survival Criteria

A structure "survives" if:
1. Final mass > 0.5 * initial mass
2. Template correlation > 0.5 (for closed structures)
3. Appropriate dynamics preserved (drift for gliders)

### Protocol

1. Place structure in padded grid
2. Run with sticky dynamics
3. Track mass, correlation, position
4. Classify outcome as ALIVE/CAPTURED/ERASED

---

## 6. Phase C: Critical Period Investigation

### Parameters

| Parameter | Value |
|-----------|-------|
| Oscillator count | 8 |
| Periods tested | 2, 3, 4, 5, 8, 15, 30 |
| Depths | {1, 2, 4, 8, 16, 32, 64} |
| Trials per condition | 10 |
| Timesteps | 200 |
| Padding | 30 cells |

### Oscillators Tested

| Name | Period | Size |
|------|--------|------|
| Blinker | 2 | 3x1 |
| Toad | 2 | 4x2 |
| Beacon | 2 | 4x4 |
| Clock | 2 | 4x4 |
| Caterer | 3 | 7x4 |
| Mold | 4 | 6x6 |
| Octagon 2 | 5 | 8x8 |
| Pentadecathlon | 15 | 16x3 |

### Survival Metric

An oscillator "survives" if:
1. Final state has >50% correlation with any phase of initial oscillator
2. Oscillation detected (activity > 0 with period)

---

## 7. Phase D: Glider Rescue Experiment

### Parameters

| Parameter | Value |
|-----------|-------|
| Grid size | 100x100 |
| Rescue fields | block, blinker, beacon |
| Distances | {5, 10, 20} cells |
| Depths | {1, 2, 4, 8, 16} |
| Trials per condition | 5 |
| Timesteps | 150 |
| Burn-in | 30 steps |

### Glider Template

```
. X .
. . X
X X X
```

All 4 rotation phases tracked.

### Rescue Field Templates

**Block (still life):**
```
X X
X X
```

**Blinker (period 2):**
```
X X X
```

**Beacon (period 2):**
```
X X . .
X X . .
. . X X
. . X X
```

### Placement Protocol

1. Place glider at (15, 15)
2. Place rescue field at (15+distance, 15+distance+5)
3. Rescue field is along glider's diagonal path

### Outcome Classification

**ALIVE:**
- Significant drift (>3 cells)
- Template correlation >0.5
- Velocity within 15% of expected

**CAPTURED:**
- Some mass persists
- No drift OR wrong velocity
- Glider absorbed into debris

**ERASED:**
- <10 valid COM measurements
- Glider mass dispersed

---

## 8. Statistical Methods

### Error Estimation

All experiments use:
- 5-10 independent trials per condition
- Mean ± standard deviation reported
- Seeds incremented by trial number

### Significance Testing

For rescue effect:
- Significant improvement defined as >20% above baseline
- Best improvement observed: +7% (not significant)

---

## 9. Software Environment

### Dependencies
- Python 3.10+
- NumPy 1.24+
- Matplotlib 3.7+
- SciPy 1.10+

### Random Number Generation
- numpy.random with explicit seeding
- Base seed: 42
- Per-trial increment: seed = 42 + trial

### Reproducibility
- All parameters stored in `verification/parameters.json`
- All seeds stored in `verification/seeds.json`
- Data checksums in `verification/checksums.md`

---

## 10. File Formats

### Data Files (JSON)
```json
{
  "experiment": "phase_d",
  "parameters": {...},
  "results": {
    "condition_key": [trial_results]
  },
  "metadata": {
    "timestamp": "ISO8601",
    "git_hash": "..."
  }
}
```

### Figure Files (PNG)
- Resolution: 150 DPI standard, 300 DPI publication
- Format: PNG with alpha channel
- Naming: `{experiment}_{content}.png`
