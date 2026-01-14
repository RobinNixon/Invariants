# Future Work and Open Problems

## 1. Substrate Generalization

### Current Coverage
This paper tested:
- Elementary CA: Rules 30, 54, 110, 184
- 2D CA: Conway's Game of Life

### Untested Substrates

**Other Cellular Automata:**
- Larger neighborhood CAs (k=5, k=7)
- Multi-state CAs (k>2)
- Totalistic CAs
- Continuous-valued CAs
- Asynchronous CAs

**Other Discrete Systems:**
- Boolean networks
- Petri nets
- Finite state machines
- Discrete event systems

**Continuous Systems:**
- Reaction-diffusion systems
- Neural networks (continuous activation)
- Fluid dynamics discretizations
- Agent-based models

### Key Questions
1. Does the basin criterion hold for continuous-valued systems?
2. How does state space size affect basin properties?
3. Are there substrates where gliders have basins?

---

## 2. Basin Quantification

### Current State
We identified basin TYPE as the predictor.
We did not quantify basin SIZE.

### Open Problems

**Efficient Basin Computation:**
- Computing exact basin size is exponential in state space
- Can we estimate basin size efficiently?
- Sampling methods for basin estimation?

**Basin Size vs Survival:**
- How does survival probability scale with basin size?
- Is there a threshold basin size for survival?
- Does basin geometry matter, not just size?

**Basin Boundaries:**
- What happens at basin boundaries?
- Are boundaries fractal? Simple?
- How do perturbations near boundaries behave?

### Proposed Approaches
1. Monte Carlo basin estimation
2. Lyapunov exponent proxies
3. Information-theoretic measures
4. Topological data analysis

---

## 3. Theoretical Derivations

### The Missing Theory

We established empirically that:
```
P(survival | depth d) = f(basin strength)
```

We lack a theoretical derivation of f.

### Desired Result

Given:
- Basin B(A) with some geometric properties
- Perturbation distribution from 1/d acceptance
- Initial state s₀ ∈ B(A)

Derive:
```
P(s_t ∈ B(A) for all t) = g(|B(A)|, d, perturbation statistics)
```

### Required Tools
1. Random walk theory on state space graphs
2. Percolation theory for basin connectivity
3. Martingale analysis for survival processes

### First Steps
- Model as random walk with absorbing boundaries
- Basin = interior, outside basin = absorbing
- Derive hitting time distributions

---

## 4. Higher Dimensions

### Current Work
2D tested (Life).
1D tested (elementary CAs).

### Untested
- 3D CAs
- Higher-dimensional lattices
- Non-Euclidean topologies
- Networks/graphs

### Key Questions
1. Do basins become more or less robust in higher dimensions?
2. Does intrinsicality hold in higher dimensions?
3. Are there dimension-specific structure types?

### Hypotheses
- Higher dimensions → larger basins (more neighbors for averaging)
- Higher dimensions → more complex attractors
- Intrinsicality should be dimension-independent

---

## 5. Continuous Time Extensions

### The Discrete-Time Assumption

All experiments used discrete time:
- CA steps are discrete
- Sticky dynamics counts discrete timesteps

### Continuous-Time Questions

1. How does temporal filtering work in continuous time?
2. What replaces "confirmation depth" in continuous dynamics?
3. Are basins still the criterion?

### Proposed Extensions

**Stochastic Differential Equations:**
```
dx = f(x)dt + σdW
```
Temporal filtering → reduced σ?

**Delay Differential Equations:**
```
dx/dt = f(x(t), x(t-τ))
```
Confirmation depth → delay τ?

**Hybrid Systems:**
Discrete mode switching with continuous state evolution.

---

## 6. Non-Uniform Filtering

### Current Assumption
Uniform filtering: same depth d everywhere.

### Realistic Scenarios
- Spatially varying noise
- Depth gradients
- Localized perturbations

### Questions
1. Can gradients create "safe zones" for gliders?
2. Does localized filtering create basin-like regions?
3. Can we engineer spatial depth patterns to protect structures?

### Potential Applications
- Noise-shaped computation regions
- Protected channels for signal propagation
- Spatially organized robustness

---

## 7. Adaptive and Learning Systems

### Static vs Adaptive

This work studied STATIC systems:
- Fixed CA rules
- Fixed filtering depth
- Fixed structures

### Adaptive Extensions

1. **Rule Learning:** Can systems evolve rules to maximize basin size?
2. **Structure Learning:** Can systems learn which structures survive?
3. **Depth Adaptation:** Can filtering depth self-tune?

### Connections to Evolution
- Natural selection = filtering for basin-possessing organisms
- Evolution discovers structures with large basins
- Extinction = failure to maintain basin

---

## 8. Information-Theoretic Formalization

### Current Understanding
- Discrete information (phase) survives
- Continuous information (position) diffuses

### Formal Questions
1. What is the channel capacity of temporally filtered CA?
2. How does depth affect mutual information preservation?
3. Is there a rate-distortion trade-off?

### Proposed Framework
```
Source → Encoder → Filtered CA → Decoder → Sink
```
- Encoder: Initialize CA with message-dependent pattern
- Filtered CA: Message-bearing structure evolves under stickiness
- Decoder: Extract message from final state

Survival = successful decoding.
Basin structures = low error probability.

---

## 9. Practical Engineering Applications

### Robust Memory Design
Use basin criterion to design:
- Noise-tolerant memory cells
- Self-correcting storage
- Distributed memory with guaranteed robustness

### Fault-Tolerant Computing
Apply basin principles to:
- Resilient microprocessors
- Self-healing networks
- Robust sensor systems

### Biological Engineering
Design synthetic biological circuits with:
- Attractor-based logic
- Basin-guaranteed stability
- Predictable robustness

---

## 10. Priority Ranking

Based on potential impact and feasibility:

| Rank | Direction | Impact | Feasibility |
|------|-----------|--------|-------------|
| 1 | Basin quantification | High | Medium |
| 2 | Theoretical derivation | High | Medium |
| 3 | Continuous substrates | High | High |
| 4 | Higher dimensions | Medium | High |
| 5 | Information theory | Medium | Medium |
| 6 | Adaptive systems | High | Low |
| 7 | Engineering applications | High | Medium |
| 8 | Non-uniform filtering | Medium | Medium |
| 9 | Continuous time | Medium | Low |

Recommended first steps:
1. Develop basin size estimation methods
2. Test on continuous-valued CAs
3. Derive survival probability from first principles
