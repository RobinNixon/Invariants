# Figure Captions

## Main Paper Figures

### Figure 1: survival_curves.png
**Caption:** Compression and activity metrics across confirmation depths for five substrates. Rule 30 (chaotic) shows remarkable depth-invariance. Rule 110 shows decreasing compression (increasing structure) with depth. Rule 54 exhibits non-monotonic activity with minimum at d=4. Rule 184 shows inverted behavior with compression increasing with depth. Life shows monotonic decrease in activity.

### Figure 2: glider_spacetime.png
**Caption:** Spacetime diagrams of Rule 110 evolution across confirmation depths d=1, 4, 8, 16. At low depth, glider dynamics dominate. At high depth, bulk structure emerges while gliders are suppressed. The transition reveals temporal filtering as a frequency-selective mechanism.

### Figure 3: glider_collision_summary.png
**Caption:** Analysis of Rule 110 glider collisions under temporal filtering. Collision outputs become cleaner (lower compression) at higher depths, contrary to initial expectations. This demonstrates that bulk-creating events survive while the input gliders are fragile.

### Figure 4: rule54_anomaly.png
**Caption:** Non-monotonic activity in Rule 54 revealing period-2 resonance. Activity minimum occurs at d=4 where temporal filter timescale matches dominant oscillation period. Analysis of transition table confirms 6/8 configurations support period-2 dynamics.

### Figure 5: rule54_spacetime.png
**Caption:** Rule 54 spacetime evolution showing scale selection under temporal filtering. At low depth, fine-scale oscillations dominate. At d=4 (resonance), these are maximally suppressed. At high depth, larger-scale coherent structures emerge.

### Figure 6: phase_b_results.png
**Caption:** Closure hypothesis test results. Original hypothesis achieves only 45.5% accuracy. Key failures: expanding patterns survive (predicted LOW), Rule 184 gliders die (predicted HIGH). Reveals that closure is necessary but not sufficient for survival.

### Figure 7: refined_hypothesis.png
**Caption:** Refined mass-rate and phase model achieving 92.3% accuracy. Structures classified by mass gain rate (amplifying/conservative/decaying) and phase type (none/periodic/continuous). Model correctly predicts most outcomes but overestimates oscillator fragility.

### Figure 8: critical_period_analysis.png
**Caption:** Phase C critical period investigation. Oscillator survival rates plotted against period/depth ratio. No threshold found: oscillators survive at >90% regardless of ratio, even when period >> depth. This reveals oscillators have fundamentally different basin structure than gliders.

### Figure 9: basin_of_attraction.png
**Caption:** Conceptual visualization of basin types. Still lifes have point basins (single state attractor). Oscillators have cyclic basins (limit cycle attractor). Amplifying patterns have large basins (many states evolve toward bulk). Gliders have no basin (they are trajectories, not attractors).

### Figure 10: glider_rescue_results.png
**Caption:** Phase D glider rescue experiment. Left: Survival curves comparing baseline (glider alone) with various rescue fields. Right: Rescue delta showing difference from baseline. No rescue field improves survival; most make it worse. Confirms basins are intrinsic and non-transferable.

## Expected File Locations

All figure files should be located in the `figures/` directory. Source data for regenerating figures is available in the `data/` directory.

## Notes on Figure Generation

- All figures generated using matplotlib with consistent styling
- Color scheme: black for baseline, green for block, blue for blinker, orange for beacon
- DPI: 150 for standard figures, 300 for publication
- File format: PNG for all figures

## Figure List Checklist

- [ ] survival_curves.png - Phase A results
- [ ] glider_spacetime.png - Rule 110 evolution
- [ ] glider_collision_summary.png - Collision purification
- [ ] rule54_anomaly.png - Non-monotonic resonance
- [ ] rule54_spacetime.png - Scale selection
- [ ] phase_b_results.png - Closure hypothesis test
- [ ] refined_hypothesis.png - Mass-rate model
- [ ] critical_period_analysis.png - Period sweep
- [ ] basin_of_attraction.png - Concept visualization
- [ ] glider_rescue_results.png - Phase D results
