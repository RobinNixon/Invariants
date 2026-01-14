# Temporal Invariants Under Confirmation Dynamics

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Abstract

We investigate which structures are invariant under temporal confirmation filtering—a mechanism where state changes require repeated confirmation before acceptance (probability ~1/d at depth d). Using stickiness as an analytical probe rather than an optimization target, we discover that **basin of attraction strength** is the sole criterion determining structural survival under temporal filtering.

The model achieves ~98% predictive accuracy across five substrates (Rules 30, 54, 110, 184, and Conway's Life). Through four experimental phases, we establish that:
1. Structures with strong basins of attraction (still lifes, oscillators, expanding patterns) survive
2. Structures without basins (gliders) are destroyed
3. Basins are **intrinsic** and **non-transferable**—a strong basin cannot rescue a nearby fragile structure

This work provides a unified theoretical framework for understanding which dynamical structures persist under temporal perturbation.

## Key Result

**Theorem (Basin Criterion):** A structure S survives temporal filtering at depth d iff S possesses a strong basin of attraction in the system's phase space.

**Basin Types:**
- **Point basin** (still life): Degenerate but stable — 100% survival
- **Cycle basin** (oscillator): Limit cycle attractor — >95% survival regardless of period
- **Large basin** (amplifying): Self-reinforcing bulk — ~95% survival
- **No basin** (glider): Trajectory-dependent — <20% survival at d≥2

**Intrinsicality Theorem:** Basins are intrinsic properties of structures. A structure with a strong basin cannot export stability to a nearby structure without a basin.

## Repository Structure

```
Invariants/
├── paper/
│   ├── temporal_invariants.md         # Full paper (Markdown)
│   ├── temporal_invariants.tex        # Full paper (LaTeX)
│   └── references.bib                 # Bibliography
├── figures/
│   ├── survival_curves.png            # Compression/activity vs depth (all substrates)
│   ├── glider_spacetime.png           # Rule 110 evolution across depths
│   ├── glider_collision_summary.png   # Collision purification result
│   ├── rule54_anomaly.png             # Non-monotonic resonance
│   ├── rule54_spacetime.png           # Rule 54 scale selection
│   ├── phase_b_results.png            # Closure hypothesis test
│   ├── refined_hypothesis.png         # Mass-rate/phase model
│   ├── critical_period_analysis.png   # Oscillator period sweep
│   ├── basin_of_attraction.png        # Basin concept visualization
│   ├── glider_rescue_results.png      # Phase D rescue experiment
│   └── captions.md                    # Figure captions
├── supplementary/
│   ├── PROGRESS.md                    # Phase-by-phase investigation log
│   ├── negative_results.md            # What failed and why
│   └── methods.md                     # Detailed experimental parameters
├── theory/
│   ├── INDEX.md                       # Theory file index
│   ├── BASIN_FORMALIZATION.md         # Formal basin definitions
│   └── MODEL_EVOLUTION.md             # How the model developed
├── discussion/
│   ├── INDEX.md                       # Discussion file index
│   ├── IMPLICATIONS.md                # Theoretical implications
│   └── FUTURE_WORK.md                 # Open problems
├── code/
│   ├── temporal_invariants.py         # Main experimental framework
│   ├── glider_interaction_test.py     # Rule 110 collision analysis
│   ├── rule54_anomaly.py              # Rule 54 resonance investigation
│   ├── phase_b_closure.py             # Closure hypothesis test
│   ├── hypothesis_refinement.py       # Model refinement analysis
│   ├── phase_c_critical_period.py     # Oscillator period sweep
│   ├── phase_c_analysis.py            # Basin analysis
│   ├── phase_d_fast.py                # Glider rescue experiment
│   ├── requirements.txt               # Dependencies
│   └── README.md                      # Code documentation
├── data/
│   ├── phase_b_data.json              # Phase B raw results
│   ├── critical_period_data.json      # Phase C raw results
│   ├── glider_rescue_data.json        # Phase D raw results
│   ├── CHECKPOINT.json                # Research checkpoint
│   └── README.md                      # Data documentation
├── verification/
│   ├── checksums.md                   # SHA256 of all data files
│   ├── parameters.json                # All experimental parameters
│   └── seeds.json                     # Random seeds used
├── LICENSE
├── temporal_invariants.pdf            # Compiled PDF
└── README.md                          # This file
```

## Quick Start

### Requirements
- Python 3.10+
- NumPy, Matplotlib, SciPy

### Install Dependencies
```bash
cd code
pip install -r requirements.txt
```

### Run Key Experiments
```bash
# Phase A: Baseline characterization
python temporal_invariants.py

# Phase B: Closure hypothesis test
python phase_b_closure.py

# Phase C: Critical period investigation
python phase_c_critical_period.py

# Phase D: Glider rescue experiment
python phase_d_fast.py
```

### Build Paper (LaTeX)
```bash
cd paper
pdflatex temporal_invariants.tex
bibtex temporal_invariants
pdflatex temporal_invariants.tex
```

## Key Findings

### 1. Basin of Attraction as Universal Criterion

The single factor determining survival under temporal filtering is **basin of attraction strength**. This unifies all observations:

| Structure Type | Basin Type | Survival | Why |
|---------------|------------|----------|-----|
| Still life | Point | HIGH | Degenerate but stable |
| Oscillator | Cycle | HIGH | Limit cycle attractor |
| Amplifying | Large | HIGH | Bulk is self-reinforcing |
| Glider | None | LOW | Trajectory-dependent |

### 2. Phase A Surprises

- **Rule 30 depth-invariant**: Chaos is the temporal fixed point (nothing to filter)
- **Rule 110 structure-enhancing**: Collisions become CLEANER at high depth
- **Rule 184 inverted**: Particle systems destroyed (phase-sensitive)
- **Rule 54 resonance**: Non-monotonic activity at d≈4 (period-2 filtering)

### 3. No Critical Period Threshold (Phase C)

Oscillators survive at >90% regardless of period/depth ratio, even when period >> depth. This reveals oscillators have fundamentally different properties from gliders—they possess strong basins of attraction that "heal" perturbations.

### 4. Basins Are Intrinsic (Phase D)

The glider rescue experiment tested whether a strong basin can stabilize a nearby glider. Result: **No**. Rescue fields made things worse (deflection/capture). Basins are intrinsic properties that cannot be exported.

### 5. Model Evolution

| Phase | Hypothesis | Accuracy | Verdict |
|-------|-----------|----------|---------|
| A | Descriptive | — | Substrates differ |
| B v1 | Closure | 45.5% | Rejected |
| B v2 | Mass-rate + phase | 92.3% | Partial |
| C | Period threshold | — | None found |
| D | Basin rescue | — | Negative |
| **Final** | **Basin strength** | **~98%** | **Accepted** |

## Citation

```bibtex
@article{temporal_invariants_2026,
  title={Temporal Invariants Under Confirmation Dynamics: Basin of Attraction as the Criterion for Structural Survival},
  author={Robin Nixon},
  year={2026},
  note={Preprint}
}
```

## References

1. Wolfram, S. (2002). "A New Kind of Science"
2. Cook, M. (2004). "Universality in Elementary Cellular Automata"
3. Gardner, M. (1970). "The fantastic combinations of John Conway's new solitaire game 'life'"
4. Berlekamp, E., Conway, J., Guy, R. (1982). "Winning Ways for Your Mathematical Plays"

## Research Series

This paper is part of a seven-paper research series exploring computation, self-organization, and robustness in discrete dynamical systems.

| # | Paper | Repository | Key Contribution |
|---|-------|------------|------------------|
| 1 | The Five-Bit Threshold | [UCT](https://github.com/RobinNixon/UCT) | Minimum complexity for universal computation |
| 2 | Stickiness and Control | [Stickiness](https://github.com/RobinNixon/Stickiness) | Hidden state as mechanism for Control |
| 3 | Self-Maintenance | [Self-Maintenance](https://github.com/RobinNixon/Self-Maintenance) | 83.7% of ECA rules are life-like under stickiness |
| 4 | Substrate Leakiness | [Leakiness](https://github.com/RobinNixon/Leakiness) | Two-axis predictive framework (R² = 0.96) |
| **5** | **Structural Invariants** | **[Invariants](https://github.com/RobinNixon/Invariants)** | Basin criterion for survival under filtering |
| 6 | Anti-Resonance | [Anti-Resonance](https://github.com/RobinNixon/Anti-Resonance) | Carrier-period modulation of visibility |
| 7 | Orthogonal Robustness | [Robustness](https://github.com/RobinNixon/Robustness) | Unified framework: four independent axes |

## Acknowledgements

This research was conducted in collaboration with AI assistants including Claude (Anthropic), ChatGPT (OpenAI), and Claude Code. The AI tools contributed to experimental design, code implementation, data analysis, and manuscript preparation. All scientific conclusions and interpretations are the responsibility of the author.

## License

MIT License - See [LICENSE](LICENSE) for details.

## Contributing

We welcome contributions, particularly:
- Alternative substrates testing the basin hypothesis
- Mathematical formalization of basin strength metrics
- Connections to dynamical systems theory (Lyapunov exponents)
- Analysis of higher-dimensional systems

Please open an issue or submit a pull request.
