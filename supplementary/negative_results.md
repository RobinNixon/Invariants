# Negative Results

Documenting what failed is as important as documenting what succeeded. This file records hypotheses that were tested and rejected, predictions that failed, and experiments that yielded null results.

---

## 1. Closure Hypothesis (Phase B)

### Hypothesis
"Temporally invariant structures are dynamically closed under the base CA rule."

A structure is dynamically closed if its evolution under the CA rule maps back to itself (still life, oscillator, or glider).

### Prediction
Closed structures survive; non-closed structures die.

### Result: FAILED (45.5% accuracy)

### Specific Failures

| Structure | Closure Type | Predicted | Observed | Discrepancy |
|-----------|-------------|-----------|----------|-------------|
| Single cell (R110) | Expanding | LOW | HIGH | Expands into bulk |
| Single cell (R54) | Expanding | LOW | HIGH | Expands into bulk |
| Rule 184 glider | Closed (glider) | HIGH | LOW | Phase-sensitive |
| Life glider | Closed (glider) | HIGH | MEDIUM | Phase-sensitive |
| R-pentomino | Expanding | LOW | HIGH | Becomes bulk |
| Block + glider | Closed | HIGH | LOW | Collision disrupts |

### Why It Failed
Closure is **necessary but not sufficient**. The hypothesis ignored:
1. Mass dynamics (amplifying vs conservative)
2. Phase sensitivity (continuous vs discrete)
3. Bulk creation mechanisms

---

## 2. Critical Period Threshold (Phase C)

### Hypothesis
"Oscillators fail when period >> depth because the temporal filter cannot 'see' the full cycle."

### Prediction
Survival drops sharply when period/depth > some critical ratio.

### Result: NO THRESHOLD FOUND

### Data

| Period/Depth Ratio | Expected Survival | Observed Survival |
|-------------------|-------------------|-------------------|
| 0.00-0.25 | >90% | 97.5% |
| 0.25-0.50 | >90% | 95.0% |
| 0.50-1.00 | ~80% | 95.0% |
| 1.00-2.00 | ~60% | 93.8% |
| 2.00-4.00 | ~40% | 96.9% |
| 4.00+ | <30% | 94.0% |

Oscillators survived at >90% across ALL ratios tested.

### Why It Failed
The hypothesis assumed oscillators needed to "complete" their cycle within the filter window. In reality, oscillators have **limit cycle attractors** - they return to oscillating even when perturbed. The mechanism is basin-based, not period-based.

---

## 3. Glider Rescue / Shepherding (Phase D)

### Hypothesis
"A glider can survive temporal filtering by coupling to a nearby structure with a strong basin of attraction."

Three possible outcomes were considered:
- Erasure: Glider dies, rescue field persists
- Capture: Glider absorbed into rescue field
- **Shepherding**: Glider persists with corrected phase

### Prediction
Some rescue field configuration enables shepherding - the basin "exports" stability to the glider.

### Result: NO SHEPHERDING DETECTED

### Data

**Best case improvement over baseline:**
- Blinker at d=8: +7% (not statistically significant)

**Typical rescue effect:**
- Block at d=1: -100% (immediate capture)
- Beacon at d=1: -100% (immediate capture)
- Blinker at d=1: -33%

### Why It Failed
Basins of attraction are **intrinsic properties**. A basin defines a set of states that evolve toward an attractor. The glider's states are not in any nearby basin - proximity doesn't change basin membership.

The rescue fields typically made things **worse**:
- Deflected the glider from its trajectory
- Captured the glider into debris
- Created interference that destroyed glider phase

---

## 4. Mass-Rate Model Oscillator Prediction (Phase B→C)

### Hypothesis
"Oscillators have MEDIUM survival because they are conservative (dM/dt = 0) with periodic phase."

### Prediction
Oscillators survive less reliably than still lifes, more reliably than gliders.

### Result: OSCILLATORS HAVE HIGH SURVIVAL

Phase C showed oscillators survive at >90% - not the ~60-70% predicted by "MEDIUM".

### Why It Failed
The model correctly identified mass-rate as important but incorrectly treated oscillators as intermediate. Oscillators have **cyclic basins** (limit cycle attractors) that provide the same robustness as point basins (still lifes).

---

## 5. Rule 30 Collapse

### Hypothesis (Implicit)
"Chaotic Rule 30 should show structure collapse under temporal filtering - the filter should suppress the chaos."

### Prediction
Compression should decrease (structure emerge) as depth increases.

### Result: RULE 30 IS DEPTH-INVARIANT

Compression remained ~2.52 bits/cell across all depths. Activity remained ~50%.

### Why It Failed
Chaos IS the fixed point. Rule 30 is already at maximum entropy - there's nothing to filter. The temporal filter acts on structure; chaos has no structure to affect.

---

## 6. Rule 184 Robustness

### Hypothesis (Implicit)
"Rule 184's simple, deterministic particle dynamics should be robust to temporal filtering."

### Prediction
Particles survive because they're simple closed trajectories.

### Result: RULE 184 PARTICLES ARE DESTROYED

Compression increased from 1.26 to 2.0 bits/cell. Particle structure was lost.

### Why It Failed
Particles require **precise timing**. The stochastic acceptance probability destroys phase relationships. Unlike oscillators (which re-lock to limit cycles), particles have no basin to return to - they're pure trajectories.

---

## Summary: What We Learned from Failures

| Failed Hypothesis | Lesson Learned |
|------------------|----------------|
| Closure | Necessary but not sufficient |
| Period threshold | Oscillators have basins, not periods |
| Shepherding | Basins are intrinsic |
| MEDIUM oscillators | Basins are binary (have/don't) |
| Rule 30 collapse | Chaos is invariant |
| Rule 184 robustness | Timing = fragility |

Each failure contributed to the final model: **basin of attraction strength is the sole criterion**.

---

## Implications for Future Work

These negative results constrain future hypotheses:

1. **Don't expect rescue mechanisms** - structures without basins cannot be stabilized by neighbors
2. **Don't expect period effects** - basin type matters, not temporal alignment
3. **Don't expect closure to predict** - dynamical properties beyond closure matter
4. **Chaos is special** - already at fixed point, not affected by filtering
5. **Timing is fragile** - any phase-sensitive structure is vulnerable
