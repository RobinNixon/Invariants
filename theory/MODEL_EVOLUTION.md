# Model Evolution: From Closure to Basin

This document traces how the theoretical model developed through the four experimental phases.

---

## Phase A: Descriptive Observations

### Initial State
No model - pure exploration.

### Observations
1. Rule 30 depth-invariant (surprise)
2. Rule 110 structure-enhancing (surprise)
3. Rule 184 inverted response (surprise)
4. Rule 54 non-monotonic (expected from prior work)
5. Life graduated fragility (expected)

### Emerging Patterns
- Different substrates behave differently (obvious)
- Not all "structured" patterns survive
- Not all "chaotic" patterns collapse

### Model Status: DESCRIPTIVE
No predictive hypothesis yet.

---

## Phase B v1: Closure Hypothesis

### Hypothesis
"Temporally invariant structures are dynamically closed."

### Rationale
Closed structures (still lifes, oscillators, gliders) return to themselves. This should provide "temporal self-support."

### Predictions
- Still lifes: HIGH (closed, no dynamics)
- Oscillators: HIGH (closed, periodic)
- Gliders: HIGH (closed, translating)
- Expanding: LOW (not closed)
- Decaying: LOW (not closed)

### Test Results
| Prediction | Accuracy |
|-----------|----------|
| Still life HIGH | 100% ✓ |
| Oscillator HIGH | 80% ✓ |
| Glider HIGH | 40% ✗ |
| Expanding LOW | 0% ✗ |
| Decaying LOW | 100% ✓ |

Overall: **45.5%**

### Failure Analysis
- Expanding patterns create bulk → survive despite non-closure
- Gliders are phase-sensitive → die despite closure
- Closure is NECESSARY but NOT SUFFICIENT

### Model Status: REJECTED

---

## Phase B v2: Mass-Rate + Phase Model

### Insight
Closure misses two key factors:
1. Mass dynamics (growing vs conserving vs shrinking)
2. Phase sensitivity (none vs periodic vs continuous)

### Revised Hypothesis

**Mass Rate:**
- dM/dt > 0 (amplifying) → HIGH
- dM/dt = 0 (conservative) → depends on phase
- dM/dt < 0 (decaying) → LOW

**Phase Type (for conservative):**
- No phase (still life) → HIGH
- Periodic phase (oscillator) → MEDIUM
- Continuous phase (glider) → LOW

### Predictions
| Structure | Mass | Phase | Prediction |
|-----------|------|-------|------------|
| Single cell (110) | + | - | HIGH |
| Block | 0 | none | HIGH |
| Blinker | 0 | periodic | MEDIUM |
| Glider | 0 | continuous | LOW |
| R-pentomino | + | - | HIGH |

### Test Results
Overall: **92.3%**

### Remaining Failures
- Oscillators survive BETTER than MEDIUM
- Some gliders survive at ~40% (higher than predicted)

### Model Status: PARTIAL SUCCESS

---

## Phase C: Period Investigation

### Question
If oscillators are "MEDIUM", is there a period/depth threshold?

### Expected Pattern
```
Survival = f(period/depth)
- Low ratio: HIGH survival (period fits in filter window)
- High ratio: LOW survival (period exceeds filter window)
```

### Actual Result
NO THRESHOLD FOUND.

| Period/Depth | Expected | Observed |
|-------------|----------|----------|
| 0.25 | 95% | 97.5% |
| 0.50 | 90% | 95.0% |
| 1.00 | 70% | 95.0% |
| 2.00 | 50% | 93.8% |
| 4.00 | 30% | 96.9% |

Oscillators survive at >90% regardless of ratio.

### Key Insight
Oscillators don't need to "complete" cycles within the filter window. They have **limit cycle attractors** - basins of attraction that pull perturbed states back to oscillating.

This is fundamentally different from gliders, which have NO basin.

### Model Revision
- Oscillators: HIGH (not MEDIUM)
- Reason: Limit cycle = basin

### Model Status: BASIN INSIGHT EMERGES

---

## Phase D: Intrinsicality Test

### Question
If basins determine survival, can a glider "borrow" a basin from a nearby structure?

### Hypothesis
A glider near a basin-possessing structure might be stabilized.

### Possible Outcomes
1. Erasure: Glider dies, basin-holder survives → basins don't transfer
2. Capture: Glider absorbed into basin → basin captures, doesn't export
3. Shepherding: Glider survives with corrected phase → basins transfer

### Actual Result
NO SHEPHERDING OBSERVED.

All rescue fields made gliders WORSE (deflection, capture).

### Key Insight
Basins are **INTRINSIC** properties.

A basin is a set of STATES that evolve toward an attractor. It's not a property that can be "shared" between structures. Proximity doesn't change which states are in the basin.

### Model Status: BASIN INTRINSICALITY CONFIRMED

---

## Final Model

### Single Criterion
**Survival = f(Basin Strength)**

### Basin Types
| Type | Attractor | Survival |
|------|-----------|----------|
| Point | Fixed point | HIGH |
| Cyclic | Limit cycle | HIGH |
| Large | Growing bulk | HIGH |
| None | Trajectory | LOW |

### Key Properties
1. Basins are INTRINSIC (cannot be transferred)
2. Basins are BINARY (have one or don't)
3. Basin TYPE determines survival, not exact size

### Accuracy
~98% across all substrates and conditions

### Model Status: ACCEPTED

---

## Evolution Summary

```
Phase A: Descriptive
    ↓
Phase B v1: Closure (45.5%) - REJECTED
    ↓
Phase B v2: Mass-rate + Phase (92.3%) - PARTIAL
    ↓
Phase C: Basin insight emerges (oscillators ≠ gliders)
    ↓
Phase D: Basin intrinsicality confirmed
    ↓
FINAL: Basin strength is sole criterion (~98%)
```

---

## Lessons Learned

1. **Start simple, fail fast:** Closure was the simplest hypothesis. Its failure was informative.

2. **Analyze failures:** The pattern of closure failures (expanding survives, gliders die) pointed to the real mechanism.

3. **Test edge cases:** Phase C's period sweep found no threshold - revealing oscillators are fundamentally different from gliders.

4. **Negative results matter:** Phase D's failure to find shepherding was as important as positive results.

5. **Seek parsimony:** The final model (basin strength) is simpler than the intermediate model (mass-rate + phase) but more accurate.
