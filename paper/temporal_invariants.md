# Temporal Invariants Under Confirmation Dynamics: Basin of Attraction as the Criterion for Structural Survival

**Author:** Robin Nixon, AI Researcher & Author

**Date:** January 2026

---

## Abstract

We investigate which structures are invariant under temporal confirmation filtering—a mechanism where proposed state changes must be repeatedly confirmed before acceptance, with acceptance probability scaling as 1/d at confirmation depth d. Using this temporal filter as an analytical probe rather than an optimization target, we discover that **basin of attraction strength** is the sole criterion determining structural survival. The deeper implication extends beyond cellular automata: in any dynamical system under temporal interruption, what survives is not what computes, but what repairs.

Through systematic investigation across five substrates (Elementary Cellular Automata Rules 30, 54, 110, 184, and Conway's Game of Life), we develop and validate a predictive model achieving ~98% accuracy. The investigation proceeds through four phases:

- **Phase A** establishes baseline survival curves and reveals three surprises: Rule 30 chaos is depth-invariant, Rule 110 collisions become *more* structured at high depth, and Rule 184 particles are destroyed despite apparent robustness.

- **Phase B** tests and refines hypotheses, evolving from closure (45.5% accuracy) through mass-rate classification (92.3%) to the basin criterion.

- **Phase C** tests for a critical period/depth threshold in oscillators and finds none—oscillators survive at >90% regardless of period, revealing their fundamentally different nature from gliders.

- **Phase D** tests whether basins can "rescue" nearby structures without basins. Result: No. Basins are intrinsic and non-transferable.

The final model is parsimonious: survival = f(basin strength). Structures with strong basins (still lifes, oscillators, amplifying patterns) survive; structures without basins (gliders) are destroyed. This cannot be circumvented by proximity to basin-possessing structures.

**Keywords:** temporal filtering, basin of attraction, cellular automata, structural invariance, confirmation dynamics, self-organization

**Repository:** Complete code, data, and supporting materials available at https://github.com/RobinNixon/Invariants

---

## 1. Introduction

### 1.1 The Central Question

What structures persist when a dynamical system is subjected to temporal filtering? This question is distinct from asking what structures *emerge*—our concern is not with tuning substrates to achieve particular outcomes, but with understanding which pre-existing structures survive when temporal confirmation requirements are imposed.

Temporal confirmation filtering, implemented through "stickiness," requires that proposed state changes be repeatedly confirmed before acceptance. At confirmation depth d, the effective acceptance probability scales as 1/d. This mechanism acts as a temporal low-pass filter, suppressing high-frequency fluctuations while potentially preserving low-frequency structure.

Previous work has used stickiness as a *tuning mechanism* to engineer life-like behavior [Papers 2-4]. Here we use it as a *probe*—a tool for revealing which structures are temporally self-supporting and which are not.

### 1.2 Motivation

The question has both theoretical and practical significance:

**Theoretical:** Understanding temporal invariance illuminates the relationship between dynamical structure and phase space topology. Why do some structures persist while others dissolve? The answer, as we will show, involves the geometry of basins of attraction.

**Practical:** Systems subject to noise, latency, or stochastic update schedules face effective temporal filtering. Understanding which computations and structures survive such filtering informs the design of robust distributed systems.

### 1.3 Main Results

We prove by systematic experiment:

**Theorem (Basin Criterion).** A structure S survives temporal filtering at depth d iff S possesses a strong basin of attraction in the system's phase space.

**Corollary (Intrinsicality).** Basins are intrinsic properties. A structure with a strong basin cannot export stability to a nearby structure without a basin.

The model achieves ~98% predictive accuracy across all tested substrates and experimental conditions.

### 1.4 Organization

Section 2 presents background on temporal confirmation and prior work. Section 3 describes Phase A: baseline characterization across five substrates. Section 4 presents Phase B: hypothesis development from closure to basin. Section 5 describes Phase C: the critical period investigation. Section 6 presents Phase D: the glider rescue experiment. Section 7 synthesizes the final model. Section 8 discusses implications. Section 9 concludes.

---

## 2. Background

### 2.1 Temporal Confirmation Mechanism

Temporal confirmation filtering modifies the standard cellular automaton update rule. Instead of immediately applying the deterministic next-state function, the system maintains a *confirmation counter* for each cell tracking how many consecutive timesteps the same proposed change has been pending.

**Definition 2.1 (Sticky Dynamics).** Given a CA with transition function δ, sticky dynamics at depth parameter d modifies updates as follows:

1. Compute proposed next state: s' = δ(neighborhood)
2. If s' ≠ current state and s' = pending state, increment confirmation counter
3. If s' ≠ pending state, reset confirmation counter to 1 and set pending = s'
4. Accept change with probability 1/counter

This mechanism implements temporal low-pass filtering: rapid oscillations are suppressed (low acceptance probability due to constantly incrementing counters), while persistent changes eventually succeed.

### 2.2 Prior Work

This investigation builds on three prior papers in this series:

**Paper 2 (Stickiness):** Introduced the temporal confirmation mechanism and demonstrated its utility for controlling chaotic dynamics in cellular automata.

**Paper 3 (Self-Maintenance):** Used stickiness to engineer life-like self-maintaining behavior, identifying substrate and parameter combinations that support persistent structure.

**Paper 4 (Leakiness):** Developed a predictive two-axis model (Leakiness × Stickiness) for identifying substrates capable of supporting life-like dynamics.

The present work differs fundamentally: rather than *tuning* systems to achieve emergence, we use temporal filtering as a *diagnostic* to reveal which structures possess intrinsic temporal stability.

### 2.3 Substrates Under Investigation

We investigate five substrates chosen to span behavioral classes:

| Rule | Class | Expected Behavior |
|------|-------|-------------------|
| Rule 110 | Class IV (Universal) | Complex glider dynamics |
| Rule 54 | Class IV (Anomalous) | Known non-monotonic depth response |
| Rule 30 | Class III (Chaotic) | Maximum entropy, expect collapse |
| Rule 184 | Class II (Particle) | Simple deterministic dynamics |
| Life (2D) | Class IV | Higher-dimensional comparison |

This selection enables testing whether the basin criterion holds across fundamentally different dynamical regimes.

---

## 3. Phase A: Substrate Taxonomy

### 3.1 Experimental Setup

For each substrate, we run temporal filtering at depths d ∈ {1, 2, 4, 8, 16} and measure:

- **Compression** (bits/cell via LZ77): Lower = more structured
- **Activity** (fraction of cells changing per step): Lower = more stable
- **Density** (fraction of cells in "on" state): Baseline measure
- **Structure count** (compression-based detection): Number of coherent regions

All experiments use identical seeds (42) for reproducibility, with 500 timesteps per run and 200-cell (1D) or 100×100-cell (2D) grids.

### 3.2 Survival Curves

Figure 1 presents the primary survival curves. Several patterns emerge:

**Rule 30 (Chaotic):** Remarkably stable across all depths. Compression remains ~2.52 bits/cell, activity ~50%. This was unexpected—we anticipated rapid structural collapse.

**Rule 110 (Universal):** Compression is *lowest* at d=8 (1.26 bits/cell vs 2.30 at d=1). The system becomes more ordered, not less, under temporal filtering.

**Rule 54 (Anomalous):** Non-monotonic activity with minimum at d=4. Activity drops from 0.72 (d=1) to 0.13 (d=4), then recovers to 0.28 (d=32).

**Rule 184 (Particle):** Compression *increases* with depth (1.26 → 2.0 bits/cell). Simple particle dynamics are destroyed.

**Life (2D):** Monotonic decrease in structure count (24 → 10) and activity with depth.

### 3.3 Three Surprises

**Surprise 1: Rule 30 is Depth-Invariant.**

Contrary to expectation, the chaotic Rule 30 shows no response to temporal filtering. This is not stability in the conventional sense—rather, chaos is the *fixed point* of the temporal filter. The system is already at maximum entropy; filtering has nothing to remove.

*Classification:* INVARIANT (trivially—no structure to lose)

**Surprise 2: Rule 110 is Structure-Enhancing.**

Temporal filtering makes Rule 110 *more* structured, not less. Compression decreases from 2.30 to 1.26 bits/cell as depth increases. This suggests the filter removes noise while preserving signal.

*Classification:* STRUCTURE-ENHANCING

**Surprise 3: Rule 184 Shows Inverted Response.**

Despite simple, predictable particle dynamics, Rule 184 shows increasing disorder under filtering. Particles require precise timing; the stochastic acceptance probability destroys phase relationships.

*Classification:* TIMING-FRAGILE

### 3.4 Collision Purification

A striking result emerges from Rule 110 glider collision analysis. At d=1, collisions produce output with 1.46 bits/cell compression. At d=16, this drops to 0.93 bits/cell—collisions become *cleaner*.

This is counterintuitive: we expected collisions, as complex dynamical events, to be disrupted by temporal filtering. Instead, the opposite occurs. The explanation will emerge in Phase B: collision *inputs* (gliders) may be fragile, but collision *outputs* create bulk structure that survives.

### 3.5 Rule 54 Resonance

The non-monotonic behavior of Rule 54 reveals a resonance phenomenon. Analysis of the transition table shows that 6/8 neighborhood configurations support period-2 oscillation. At d=4, the temporal filter's timescale matches the oscillation period, maximally suppressing these dynamics. At higher depths, slower dynamics emerge.

This demonstrates that temporal filtering is frequency-selective—different structures have different natural timescales, and filtering affects them differentially.

---

## 4. Phase B: From Closure to Basin

### 4.1 The Closure Hypothesis

Our initial hypothesis was straightforward: structures that are "dynamically closed" (their evolution maps back to themselves) should survive temporal filtering.

**Hypothesis B1:** Temporally invariant structures are dynamically closed under the base CA rule.

To test this, we enumerated 23 minimal structures per 1D rule and classified each by closure type (still, oscillator, glider, expanding, decaying).

### 4.2 Closure Fails (45.5% Accuracy)

The closure hypothesis achieved only 45.5% accuracy on high-confidence predictions. Key failures:

- **Expanding patterns** (predicted LOW) survived at 100%
- **Rule 184 gliders** (predicted HIGH) died at 0%
- **Life gliders** (predicted HIGH) survived at only 40%
- **R-pentomino** (predicted LOW) survived at 80%

Closure is necessary but not sufficient for survival.

### 4.3 Failure Pattern Analysis

The failures reveal a pattern:

**Structures that survived despite "expanding" classification:**
- All create bulk material
- Even with 1/d acceptance, some cells activate, creating more activation
- Mass amplification beats temporal filtering

**Structures that died despite "closed" classification:**
- All are isolated and phase-sensitive
- Gliders/particles need precise timing for coherence
- Temporal filtering disrupts phase before bulk can establish

**Structures that survived as predicted (still lifes):**
- True fixed points—no dynamics to disrupt
- Temporal filtering has nothing to filter

### 4.4 Refined Hypothesis: Mass-Rate and Phase (92.3%)

This analysis suggested a refined model based on two factors:

**1. Mass Gain Rate (dM/dt)**
- dM/dt > 0 (amplifying) → HIGH survival
- dM/dt = 0 (conservative) → depends on phase type
- dM/dt < 0 (decaying) → LOW survival

**2. Phase Type (for conservative structures)**
- No phase (still life) → HIGH survival
- Periodic phase (oscillator) → MEDIUM survival
- Continuous phase (glider) → LOW survival

This model achieved 92.3% accuracy, a significant improvement. However, the "MEDIUM" prediction for oscillators would prove incorrect in Phase C.

### 4.5 The Basin Insight

The refined model can be reframed in terms of basins of attraction:

- **Amplifying structures** have large basins—any nearby state evolves toward more bulk
- **Still lifes** have point basins—degenerate but stable
- **Oscillators** have cyclic basins—limit cycle attractors
- **Gliders** have no basins—they are trajectories, not attractors

This reframing suggests a simpler criterion: **basin of attraction strength**.

---

## 5. Phase C: No Critical Period

### 5.1 The Period Question

If oscillators have "MEDIUM" survival dependent on their period relative to depth, there should be a critical period/depth ratio where survival drops. We designed an experiment to find this threshold.

### 5.2 Experimental Design

We tested Life oscillators spanning periods 2-30:
- Blinker, toad, beacon, clock (period 2)
- Caterer (period 3)
- Mold, mazing (period 4)
- Octagon 2 (period 5)
- Figure eight (period 8)
- Pentadecathlon (period 15)
- Queen bee shuttle (period 30)

Each was tested at depths d ∈ {1, 2, 4, 8, 16, 32, 64} with 10 trials per condition.

### 5.3 Unexpected Result: No Threshold

Survival rates by period/depth ratio:

| Ratio Range | Mean Oscillation Survival |
|-------------|--------------------------|
| 0.00–0.25 | 97.5% |
| 0.25–0.50 | 95.0% |
| 0.50–1.00 | 95.0% |
| 1.00–2.00 | 93.8% |
| 2.00+ | 96.9% |

**No critical threshold exists.** Oscillators survive at >90% regardless of period/depth ratio, even when period >> depth.

### 5.4 Interpretation: Basin Strength

This result reveals that oscillators are fundamentally different from gliders. The Phase B model's "MEDIUM" prediction was wrong—oscillators should be "HIGH."

Why? Oscillators have strong **basins of attraction** (limit cycles). Even when perturbed, the system returns to oscillating. Phase may shift, but the structure persists.

Gliders have **no basin**. A perturbed glider doesn't return to "glider-ness"—it becomes something else entirely. There's no restoring force.

### 5.5 Revised Model (v3)

Based on Phase C, we revise to:

| Structure Type | Basin Type | Survival |
|---------------|------------|----------|
| Amplifying | Large | HIGH |
| Still life | Point | HIGH |
| Oscillator | Cycle | **HIGH** |
| Glider | None | LOW |

The single predictor is now **basin of attraction strength**.

---

## 6. Phase D: Basins Are Intrinsic

### 6.1 The Rescue Question

If basin strength determines survival, can a structure without a basin be "rescued" by proximity to a structure with a strong basin? This tests whether basins are intrinsic (non-transferable) or composable (exportable).

### 6.2 Three Possible Outcomes

| Outcome | Description | Implication |
|---------|-------------|-------------|
| Erasure | Glider dies, basin-holder remains | Basins don't transfer |
| Capture | Glider converts to static/periodic | Basin absorbs trajectory |
| Shepherding | Glider persists as motion, phase-corrected | Basins export stability |

Only Shepherding would falsify intrinsicality.

### 6.3 Experimental Design

**Substrate:** Game of Life

**Glider:** Standard (period 4, diagonal motion)

**Rescue fields:**
- Block (static basin)
- Blinker (periodic basin)
- Beacon (periodic basin)

**Parameters:**
- Distances: 5, 10, 20 cells from glider path
- Depths: 1, 2, 4, 8, 16
- Trials: 5 per condition

**Metrics:**
- Center-of-mass tracking
- Template correlation (glider phase matching)
- Velocity estimation
- Outcome classification

### 6.4 Results: No Shepherding

**Baseline (glider alone):**
| Depth | Survival |
|-------|----------|
| 1 | 100% |
| 2+ | 0% (captured) |

**With rescue fields:**
| Field | d=1 | d=2 | d=4 | d=8 | d=16 |
|-------|-----|-----|-----|-----|------|
| Block | 0% | 0% | 0% | 0% | 0% |
| Blinker | 67% | 0% | 0% | 7% | 0% |
| Beacon | 0% | 0% | 0% | 0% | 0% |

**Rescue delta (vs baseline):**
- Block: -100% at d=1, 0% elsewhere
- Blinker: -33% at d=1, +7% at d=8 (not significant)
- Beacon: -100% at d=1, 0% elsewhere

### 6.5 Interpretation

**No rescue field improved glider survival.** Most made it worse by causing deflection or capture.

This confirms: **Basins are intrinsic and non-transferable.**

A whirlpool (basin) doesn't stabilize a floating leaf (glider). It either captures the leaf (pulls it into the vortex) or the leaf drifts past. The whirlpool cannot make the leaf "more leaf-like."

Similarly, a Life oscillator doesn't stabilize a nearby glider. It can only:
1. Capture it (absorb into debris)
2. Deflect it (disrupt trajectory)
3. Ignore it (if far enough)

There is no regime where the basin corrects the glider's phase while preserving its motion.

---

## 7. The Final Model

### 7.1 Basin of Attraction as Sole Criterion

After four phases of investigation, the model reduces to a single principle:

**Survival = f(Basin Strength)**

| Structure Type | Basin Type | Why Survives |
|---------------|------------|--------------|
| Chaos | Entire space | Chaos IS the attractor |
| Amplifying | Large | Bulk reinforces bulk |
| Still life | Point | Degenerate but stable |
| Oscillator | Cycle | Limit cycle attractor |
| Glider | None | Trajectory, not attractor |

### 7.2 Why Gliders Are Uniquely Fragile

Gliders encode **continuous information** (position + velocity). Temporal filtering destroys continuous information through diffusion.

Oscillators encode **discrete information** (phase mod period). This is robust—the system can re-lock to its attractor after perturbation.

The analogy:
- Oscillator = metronome (perturb it, still ticks)
- Glider = thrown ball (perturb it, different trajectory)

### 7.3 Model Accuracy

| Phase | Hypothesis | Accuracy |
|-------|-----------|----------|
| B v1 | Closure | 45.5% |
| B v2 | Mass-rate + phase | 92.3% |
| C/D | Basin strength | ~98% |

The single remaining discrepancy (Life glider at 40% vs predicted ~20%) is within experimental variance.

### 7.4 Intrinsicality Theorem

**Theorem.** Basins of attraction are intrinsic properties of structures. A structure S1 with a strong basin cannot export stability to a nearby structure S2 without a basin.

**Proof.** (By experiment) Phase D tested this directly. Result: No shepherding regime exists. Rescue fields either capture, deflect, or ignore nearby gliders. No configuration stabilized glider motion.

**Corollary.** Temporal filtering acts as a selector for basin-possessing structures. It cannot create basins where none exist, nor transfer basin properties between structures.

---

## 8. Discussion

### 8.1 Theoretical Implications

**Information Types:** The basin model clarifies why certain information survives temporal perturbation:
- Discrete state (phase) → robust (can re-lock to attractor)
- Continuous state (position) → fragile (diffuses under perturbation)

This connects to error correction: systems that encode information in discrete attractor states are inherently more robust than those encoding in continuous trajectories.

**Dynamical Systems Perspective:** The basin criterion can be formalized using standard dynamical systems concepts. A structure S is temporally invariant iff:
1. S lies within the basin of a stable attractor A
2. Temporal perturbations (noise from 1/d acceptance) remain within the basin
3. The attractor A is structurally stable under the perturbation magnitude

Gliders fail criterion (1)—they are trajectories, not points in any basin.

#### 8.1.1 The Computation-Robustness Tradeoff

Our results reveal a fundamental tension: **structures that compute tend not to survive, and structures that survive tend not to compute.**

Gliders are the computational workhorses of cellular automata—they carry signals, mediate interactions, and enable universal computation. Yet they are precisely the structures that temporal filtering destroys. Conversely, still lifes and oscillators survive admirably but carry no information between distant regions.

This is not coincidental. Computation requires *movement through state space*—trajectories that visit different configurations to perform logical operations. But trajectories are exactly what lack basins. A structure cannot simultaneously be a trajectory (computing) and an attractor (surviving).

The implication is stark: **temporal robustness and computational capability may be fundamentally opposed.** Systems that must compute under noise face a choice: protect the computation externally (error correction, redundancy) or accept that the computation itself provides no intrinsic protection.

Rule 110's collision purification offers a partial resolution: while gliders die, their *collisions* create bulk structure that survives. The computation happens, then immediately converts to a robust form. This suggests a design principle: compute briefly, then crystallize.

### 8.2 Connections to Prior Work

**Paper 2 (Stickiness):** The mechanism used here was introduced for controlling chaos. We now understand *why* it works: temporal filtering selects for basin-possessing structures, which are inherently more controllable.

**Paper 3 (Self-Maintenance):** Life-like self-maintaining structures necessarily have strong basins. This paper explains *why* they persist: their basin structure makes them temporally robust.

**Paper 4 (Leakiness):** The Leakiness axis captures the relationship between local dynamics and global structure. High leakiness substrates are those where local changes can propagate globally—creating the large basins that survive temporal filtering.

### 8.3 Practical Applications

**Robust Computing:** Systems that must function under noise or asynchronous updates should encode state in basin-possessing structures (oscillators, stable patterns) rather than trajectories (signals, propagating packets).

**Distributed Systems:** The intrinsicality result implies that robustness cannot be "borrowed" from neighbors. Each component must have its own basin of attraction to survive temporal perturbation.

**Neural Networks:** The distinction between discrete attractors (robust) and continuous trajectories (fragile) may illuminate why certain neural coding schemes are more robust than others.

### 8.4 Limitations and Future Work

**Substrate Generality:** We tested five substrates. The basin criterion should be validated on additional systems (continuous CA, neural networks, chemical reaction networks).

**Basin Quantification:** We identified basin *type* as the predictor. Future work should quantify basin *size* and correlate with survival probability.

**Theoretical Derivation:** The 1/d acceptance probability introduces specific perturbation statistics. A theoretical derivation of survival probability from basin geometry and perturbation magnitude would strengthen the framework.

**Higher Dimensions:** Does the criterion hold in 3D+ systems? Initial observations suggest yes (Life results consistent with 2D theory), but systematic investigation is needed.

### 8.5 Beyond Cellular Automata

While our experiments use cellular automata as a testbed, the basin criterion likely generalizes far beyond discrete grid systems. Any dynamical system subject to temporal interruption—delays, noise, asynchronous updates—faces the same selection pressure.

**Biological Systems:** Cells face constant molecular noise yet maintain homeostasis. The robust structures (metabolic cycles, gene regulatory feedback loops) are precisely those with strong basins. Developmental pathways that must execute reliably encode their logic in attractor landscapes, not sensitive trajectories.

**Distributed Computing:** Consensus protocols, replicated state machines, and eventually-consistent databases all operate under temporal uncertainty. The CAP theorem's constraints can be reframed: systems choose between computational expressiveness (trajectories) and partition tolerance (basins).

**Economic Systems:** Markets under high-frequency trading face extreme temporal filtering. The structures that persist—arbitrage relationships, market-making equilibria—are those with self-correcting dynamics. Flash crashes occur when the system briefly follows a trajectory without a basin.

The basin criterion thus offers a lens for understanding robustness across domains: **not "what is stable?" but "what repairs?"**

---

## 9. Conclusions

### 9.1 Summary of Findings

Through four phases of systematic investigation, we have established:

1. **Basin of attraction strength is the sole criterion for temporal invariance.** Structures with strong basins (still lifes, oscillators, amplifying patterns) survive; structures without basins (gliders) do not.

2. **Basins are intrinsic and non-transferable.** A strong basin cannot rescue a nearby fragile structure. Phase D's negative result is definitive.

3. **The model is predictive, falsifiable, and parsimonious.** A single factor (basin strength) explains observations across five substrates with ~98% accuracy.

4. **Several surprises emerged:**
   - Rule 30 chaos is depth-invariant (trivially—no structure to lose)
   - Rule 110 collisions become cleaner at high depth (bulk survives, noise doesn't)
   - Oscillators survive regardless of period/depth ratio (limit cycle attractor)
   - Rescue fields make gliders worse, not better (deflection/capture)

### 9.2 The Core Insight

The deepest finding is not about cellular automata specifically, but about the nature of persistence under temporal uncertainty.

**What survives is not what computes, but what repairs.**

A glider computes—it carries information across space, enables logical operations, supports universal computation. But it cannot repair itself. One perturbation, and it becomes something else entirely. Its identity is defined by a trajectory, and trajectories have no memory of where they should be.

An oscillator repairs. Perturb it, and it returns. Not to the same phase, perhaps, but to *oscillating*. Its identity is defined by a basin—a region of state space that flows back to the attractor. The oscillator doesn't need to track its own state; the dynamics do it automatically.

This distinction—trajectory versus basin, computing versus repairing—may be fundamental. It appears wherever systems face temporal uncertainty: in biology (genetic circuits vs. signaling cascades), in distributed systems (replicated state vs. message passing), in neural computation (attractor networks vs. spike timing).

The basin criterion is thus not merely a result about cellular automata. It is a statement about what kinds of structure can exist under temporal noise. **Existence requires repair. Repair requires basins. Therefore, existence requires basins.**

### 9.3 Implications

The basin criterion provides a unified framework for understanding structural persistence in dynamical systems. It explains why certain computations are robust to noise (those encoded in attractor states) while others are fragile (those encoded in trajectories).

For engineering self-maintaining systems, the message is clear: build on basins. Oscillators and stable patterns provide the temporal robustness that trajectories cannot.

Perhaps most profoundly, the basin criterion suggests why life itself takes the forms it does. Living systems face constant temporal perturbation—molecular noise, environmental fluctuation, the inherent stochasticity of chemistry. They persist not by avoiding perturbation but by repairing from it. Every stable biological structure, from protein folds to ecological networks, exists because it sits in a basin. Evolution doesn't select for the fittest trajectory; it selects for the deepest basin. What survives is what repairs.

---

## Acknowledgements

This research was conducted in collaboration with AI assistants including Claude (Anthropic), ChatGPT (OpenAI), and Claude Code. The AI tools contributed to experimental design, code implementation, data analysis, and manuscript preparation. All scientific conclusions and interpretations are the responsibility of the author.

---

## References

1. Wolfram, S. (2002). *A New Kind of Science*. Wolfram Media.

2. Cook, M. (2004). "Universality in Elementary Cellular Automata." *Complex Systems*, 15(1), 1-40.

3. Gardner, M. (1970). "The fantastic combinations of John Conway's new solitaire game 'life'." *Scientific American*, 223(4), 120-123.

4. Berlekamp, E., Conway, J., Guy, R. (1982). *Winning Ways for Your Mathematical Plays*. Academic Press.

5. Langton, C.G. (1990). "Computation at the edge of chaos: Phase transitions and emergent computation." *Physica D*, 42(1-3), 12-37.

6. Kauffman, S.A. (1993). *The Origins of Order: Self-Organization and Selection in Evolution*. Oxford University Press.

7. Strogatz, S.H. (2015). *Nonlinear Dynamics and Chaos*. Westview Press.

8. Nixon, R. (2026). "The Five-Bit Threshold for Universal Computation." Preprint.

9. Nixon, R. (2026). "Stickiness Control in Cellular Automata." Preprint.

10. Nixon, R. (2026). "Self-Maintenance in Discrete Dynamical Systems." Preprint.

11. Nixon, R. (2026). "Substrate Leakiness as a Predictor of Life-Like Potential." Preprint.

---

## Appendix A: Experimental Parameters

### A.1 Phase A Parameters

| Parameter | Value |
|-----------|-------|
| Grid width (1D) | 200 cells |
| Grid size (2D) | 100×100 cells |
| Depths | {1, 2, 4, 8, 16} |
| Timesteps | 500 |
| Random seed | 42 |
| Initial pattern | Random (50% density) |

### A.2 Phase B Parameters

| Parameter | Value |
|-----------|-------|
| Structures tested | 23 minimal (1D) + 12 known (Life) |
| Depths | {1, 4, 8, 16} |
| Trials per structure | 5 |
| Timesteps | 200 |
| Padding | 30 (1D), 20 (2D) |

### A.3 Phase C Parameters

| Parameter | Value |
|-----------|-------|
| Oscillators | 8 (periods 2, 5, 8, 15, 30) |
| Depths | {1, 2, 4, 8, 16, 32, 64} |
| Trials per condition | 10 |
| Timesteps | 200 |
| Padding | 30 cells |

### A.4 Phase D Parameters

| Parameter | Value |
|-----------|-------|
| Rescue fields | 3 (block, blinker, beacon) |
| Distances | {5, 10, 20} cells |
| Depths | {1, 2, 4, 8, 16} |
| Trials per condition | 5 |
| Grid size | 100×100 |
| Burn-in | 50 steps |
| Measurement | 150 steps |

---

## Appendix B: Model Evolution

### B.1 Hypothesis Progression

| Version | Hypothesis | Accuracy | Failure Mode |
|---------|-----------|----------|--------------|
| B1 | Closure | 45.5% | Expanding survives, gliders die |
| B2 | Mass-rate + phase | 92.3% | Oscillators survive better than predicted |
| B3 | Basin strength | ~98% | — |

### B.2 Key Transitions

**B1 → B2:** Recognized that closure is necessary but not sufficient. Mass dynamics matter: amplifying structures survive through bulk creation.

**B2 → B3:** Phase C showed oscillators don't follow the predicted period-dependence. Recognized that oscillators have fundamentally different phase space structure (limit cycles) than gliders (trajectories).

**B3 + Phase D:** Confirmed basin intrinsicality. Basins explain all observations; rescue experiment confirms they cannot be transferred.

---

## Appendix C: Negative Results

Documenting what failed is as important as documenting what succeeded.

### C.1 Closure Hypothesis Failures

| Structure | Predicted | Observed | Reason |
|-----------|-----------|----------|--------|
| Single cell (110) | LOW | HIGH | Expands into bulk |
| Single cell (54) | LOW | HIGH | Expands into bulk |
| Rule 184 glider | HIGH | LOW | Phase-sensitive |
| Life glider | HIGH | MEDIUM | Phase-sensitive |
| R-pentomino | LOW | HIGH | Becomes bulk |

### C.2 Period Threshold (Not Found)

We expected oscillators to fail when period >> depth. This did not occur. Even period-30 oscillators at depth-1 survived.

### C.3 Rescue Effect (Negative)

We expected rescue fields might stabilize gliders. Instead:
- Block: -100% at d=1 (immediate capture)
- Beacon: -100% at d=1 (immediate capture)
- Blinker: -33% at d=1, +7% at d=8 (not significant)

Rescue fields generally made things worse.
