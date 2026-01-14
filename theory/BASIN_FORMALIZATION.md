# Basin of Attraction: Formal Definitions

## 1. Basic Definitions

### 1.1 State Space

Let Σ be the state space of a cellular automaton:
- For 1D CA with n cells: Σ = {0,1}^n
- For 2D Life with n×m cells: Σ = {0,1}^(n×m)

### 1.2 Transition Function

Let φ: Σ → Σ be the deterministic transition function defined by the CA rule.

### 1.3 Trajectory

A trajectory starting from state s₀ is the sequence:
```
T(s₀) = (s₀, s₁, s₂, ...) where sₜ₊₁ = φ(sₜ)
```

### 1.4 Attractor

An attractor A ⊆ Σ is a minimal non-empty set such that:
1. φ(A) ⊆ A (forward invariance)
2. For all proper subsets A' ⊂ A, φ(A') ⊄ A' (minimality)

### 1.5 Basin of Attraction

The basin of attraction B(A) of attractor A is:
```
B(A) = { s ∈ Σ : ∃t ≥ 0 such that φᵗ(s) ∈ A }
```

All states that eventually reach the attractor.

---

## 2. Basin Types

### 2.1 Point Basin (Still Life)

**Definition:** A point attractor is a singleton A = {s*} where φ(s*) = s*.

**Properties:**
- Basin B({s*}) includes all states that evolve to s*
- Degenerate but stable - no dynamics within attractor
- Perturbations within basin return to s*

**Examples in Life:**
- Block: 2×2 square
- Beehive: 6-cell hexagonal
- Loaf: 7-cell structure

**Survival under filtering:** HIGH
- No temporal dynamics to disrupt
- Filter has nothing to filter

### 2.2 Cyclic Basin (Oscillator)

**Definition:** A cyclic attractor is a set A = {s₁, s₂, ..., sₚ} where:
- φ(sᵢ) = sᵢ₊₁ for i < p
- φ(sₚ) = s₁
- Period p ≥ 2

**Properties:**
- Basin includes all states that reach the cycle
- Limit cycle dynamics - system oscillates forever
- Phase may shift under perturbation, but cycle persists

**Examples in Life:**
- Blinker (p=2): 3 cells oscillating
- Toad (p=2): 6 cells oscillating
- Pentadecathlon (p=15): 12 cells

**Survival under filtering:** HIGH
- Perturbations shift phase but cycle is stable attractor
- System re-locks to nearest phase of limit cycle

### 2.3 Large Basin (Amplifying)

**Definition:** A large basin is associated with an attractor that "grows" from small seeds.

More precisely: For patterns P, the amplifying basin B_amp(P) contains all states where:
```
|φᵗ(s)| > |s| for some t > 0
```
where |·| denotes mass (number of ON cells).

**Properties:**
- Even under stochastic filtering, some growth occurs
- Growth creates more cells that can grow further
- Self-reinforcing dynamics

**Examples:**
- Single cell in Rule 110 → expands into bulk
- R-pentomino in Life → creates large debris field

**Survival under filtering:** HIGH
- Mass amplification beats 1/d acceptance probability
- Even if most changes rejected, enough succeed to grow

### 2.4 Null Basin (Glider)

**Definition:** A glider is a pattern that translates through space:
```
G = {g₁, g₂, ..., gₚ} where gᵢ₊₁ = translate(gᵢ, v) for some velocity v
```

**Key property:** Gliders have NO basin of attraction.

They are **trajectories**, not attractors. There is no set of states that "evolve toward" a glider - rather, a glider IS a trajectory through state space.

**Proof that gliders lack basins:**

Suppose glider G had a basin B(G). Then for any s ∈ B(G), there exists t such that φᵗ(s) is "the glider G". But glider position changes continuously - there is no fixed attractor to converge to.

The "glider" is a pattern of dynamics, not a set of states.

**Survival under filtering:** LOW
- Perturbation changes trajectory
- No restoring force to return to "glider-ness"
- Position information (continuous) diffuses

---

## 3. Basin Strength

### 3.1 Quantitative Definition

Basin strength S(A) can be quantified as:
```
S(A) = |B(A)| / |Σ|
```
The fraction of state space that evolves to attractor A.

### 3.2 Qualitative Categories

For practical purposes, we use qualitative categories:

| Category | Basin Fraction | Survival |
|----------|---------------|----------|
| Strong | > 10⁻² | HIGH |
| Moderate | 10⁻⁴ to 10⁻² | MEDIUM |
| Weak | < 10⁻⁴ | LOW |
| None | 0 | VERY LOW |

### 3.3 Perturbation Robustness

Under perturbation of magnitude ε, a state s remains in basin B(A) if:
```
d(s, s') < ε → s' ∈ B(A)
```

This connects basin size to perturbation robustness.

---

## 4. The Intrinsicality Theorem

### 4.1 Statement

**Theorem:** Basins of attraction are intrinsic properties of structures. A structure S₁ with a strong basin cannot export stability to a nearby structure S₂ without a basin.

### 4.2 Formal Statement

Let S₁ have basin B(A₁) and S₂ have null basin (S₂ is a glider).

Consider the composite system S₁ ∪ S₂ at distance d.

**Claim:** There exists no distance d such that S₂ gains a non-trivial basin through interaction with S₁.

### 4.3 Proof Sketch

1. Basin B(A₁) consists of states evolving to attractor A₁
2. Glider S₂'s trajectory T(S₂) passes through state space
3. Interaction outcomes:
   - T(S₂) ∩ B(A₁) ≠ ∅ → Capture (S₂ absorbed into A₁)
   - T(S₂) deflected by S₁ → Deflection (new trajectory, still no basin)
   - T(S₂) far from B(A₁) → Ignore (no interaction)
4. No outcome creates a basin for S₂

The key insight: **basin membership is a property of states, not structures**. Proximity to S₁ doesn't change which states are in B(A₁).

### 4.4 Physical Analogy

A whirlpool (basin) doesn't make a floating leaf (glider) "more leaf-like". It either:
- Captures the leaf (pulls into vortex)
- Ignores the leaf (if far enough away)

The whirlpool cannot export its stability to the leaf.

---

## 5. Connections to Dynamical Systems Theory

### 5.1 Lyapunov Stability

Attractors with basins correspond to Lyapunov-stable equilibria or limit cycles. The basin is the domain of attraction in classical terminology.

### 5.2 Structural Stability

A basin is robust iff the attractor is structurally stable - small perturbations to the dynamics don't destroy the attractor.

### 5.3 Information Geometry

- **Discrete information** (oscillator phase): Encoded in attractor → robust
- **Continuous information** (glider position): Encoded in trajectory → fragile

This connects to rate-distortion theory and robust coding.

---

## 6. Open Questions

1. **Basin size quantification:** Can we compute basin size efficiently for specific structures?

2. **Basin boundaries:** How do perturbations near basin boundaries behave?

3. **Higher dimensions:** Do these definitions extend cleanly to 3D+ systems?

4. **Continuous time:** How do basins behave in continuous-time dynamical systems under temporal filtering?
