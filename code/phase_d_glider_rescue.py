"""
Phase D: Glider Rescue Experiment
==================================

Question: Can a glider survive temporal filtering by coupling to a
nearby structure that has a basin of attraction?

Three possible outcomes:
  - ERASURE: Glider dies, basin-holder remains (null result)
  - CAPTURE: Glider converts to periodic/static object
  - SHEPHERDING: Glider persists as motion, phase-corrected by neighbor

Only Capture and Shepherding count as rescue.
Shepherding is the most interesting - basins export stability to trajectories.
"""

import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional
from enum import Enum
import json
from collections import defaultdict

from temporal_invariants import SubstrateLife, StickyEngine, compression_ratio


# =============================================================================
# TEMPLATES AND PATTERNS
# =============================================================================

# Standard Life glider (period 4, moves 1 cell diagonally per period)
GLIDER_TEMPLATE = np.array([
    [0, 1, 0],
    [0, 0, 1],
    [1, 1, 1]
], dtype=np.uint8)

# All 4 phases of the glider
GLIDER_PHASES = [
    np.array([[0,1,0],[0,0,1],[1,1,1]], dtype=np.uint8),  # Phase 0
    np.array([[1,0,0],[1,0,1],[1,1,0]], dtype=np.uint8),  # Phase 1
    np.array([[1,1,1],[1,0,0],[0,1,0]], dtype=np.uint8),  # Phase 2
    np.array([[0,1,1],[1,0,1],[0,0,1]], dtype=np.uint8),  # Phase 3
]

# Rescue field templates
RESCUE_FIELDS = {
    'block': np.array([[1,1],[1,1]], dtype=np.uint8),
    'beehive': np.array([[0,1,1,0],[1,0,0,1],[0,1,1,0]], dtype=np.uint8),
    'blinker': np.array([[1,1,1]], dtype=np.uint8),
    'toad': np.array([[0,1,1,1],[1,1,1,0]], dtype=np.uint8),
    'beacon': np.array([[1,1,0,0],[1,1,0,0],[0,0,1,1],[0,0,1,1]], dtype=np.uint8),
}

RESCUE_TYPES = {
    'block': 'static',
    'beehive': 'static',
    'blinker': 'periodic',
    'toad': 'periodic',
    'beacon': 'periodic',
}


class Outcome(Enum):
    ALIVE = "alive"
    CAPTURED = "captured"
    ERASED = "erased"
    UNKNOWN = "unknown"


# =============================================================================
# GLIDER TRACKING
# =============================================================================

def compute_center_of_mass(state: np.ndarray, region: Tuple[int,int,int,int] = None) -> Tuple[float, float]:
    """Compute center of mass of active cells in region."""
    if region:
        y1, y2, x1, x2 = region
        substate = state[y1:y2, x1:x2]
        offset_y, offset_x = y1, x1
    else:
        substate = state
        offset_y, offset_x = 0, 0

    total_mass = np.sum(substate)
    if total_mass == 0:
        return (np.nan, np.nan)

    y_indices, x_indices = np.where(substate > 0)
    com_y = np.mean(y_indices) + offset_y
    com_x = np.mean(x_indices) + offset_x
    return (com_y, com_x)


def template_correlation(state: np.ndarray, template: np.ndarray,
                         center: Tuple[int, int]) -> float:
    """
    Compute correlation between state region and template.
    Returns max correlation across small shifts to handle sub-cell positioning.
    """
    th, tw = template.shape
    cy, cx = int(center[0]), int(center[1])

    max_corr = 0.0

    # Search in small neighborhood
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            y1 = cy - th//2 + dy
            x1 = cx - tw//2 + dx
            y2 = y1 + th
            x2 = x1 + tw

            if y1 < 0 or x1 < 0 or y2 > state.shape[0] or x2 > state.shape[1]:
                continue

            region = state[y1:y2, x1:x2]
            if region.shape != template.shape:
                continue

            # Normalized correlation
            r_flat = region.flatten().astype(float)
            t_flat = template.flatten().astype(float)

            if np.std(r_flat) > 0 and np.std(t_flat) > 0:
                corr = np.corrcoef(r_flat, t_flat)[0, 1]
                max_corr = max(max_corr, corr)

    return max_corr


def best_template_match(state: np.ndarray, center: Tuple[int, int]) -> Tuple[float, int]:
    """Find best matching glider phase at given center."""
    best_corr = 0.0
    best_phase = -1

    for phase_idx, template in enumerate(GLIDER_PHASES):
        corr = template_correlation(state, template, center)
        if corr > best_corr:
            best_corr = corr
            best_phase = phase_idx

    return best_corr, best_phase


def estimate_velocity(positions: List[Tuple[float, float]],
                      window: int = 8) -> Tuple[float, float]:
    """Estimate velocity from position history."""
    if len(positions) < window:
        return (np.nan, np.nan)

    recent = positions[-window:]
    valid = [(y, x) for y, x in recent if not np.isnan(y)]

    if len(valid) < 2:
        return (np.nan, np.nan)

    # Linear fit
    times = np.arange(len(valid))
    ys = [p[0] for p in valid]
    xs = [p[1] for p in valid]

    if len(set(ys)) > 1:
        vy = np.polyfit(times, ys, 1)[0]
    else:
        vy = 0.0

    if len(set(xs)) > 1:
        vx = np.polyfit(times, xs, 1)[0]
    else:
        vx = 0.0

    return (vy, vx)


# =============================================================================
# EXPERIMENT SETUP
# =============================================================================

@dataclass
class ExperimentConfig:
    """Configuration for a single rescue experiment."""
    rescue_field: str  # 'block', 'blinker', etc. or 'none'
    distance: int  # cells from glider path
    lateral_offset: int  # cells perpendicular to path
    rescue_phase: int  # phase of oscillator (0 for static)
    depth: int
    grid_size: int = 120
    burn_in: int = 50  # steps before measurement
    measure_steps: int = 200
    seed: int = 42


@dataclass
class ExperimentResult:
    """Results from a single experiment."""
    config: ExperimentConfig
    outcome: Outcome
    com_history: List[Tuple[float, float]]
    velocity_history: List[Tuple[float, float]]
    correlation_history: List[float]
    final_velocity: Tuple[float, float]
    final_correlation: float
    mass_in_glider_region: List[int]
    mass_in_rescue_region: List[int]


def setup_experiment(config: ExperimentConfig) -> Tuple[SubstrateLife, Tuple[int,int], Tuple[int,int]]:
    """
    Set up the experiment grid with glider and rescue field.

    Returns: (substrate, glider_start, rescue_center)
    """
    substrate = SubstrateLife(config.grid_size, config.grid_size)
    state = np.zeros((config.grid_size, config.grid_size), dtype=np.uint8)

    # Place glider in upper-left quadrant, moving toward lower-right
    glider_y = 20
    glider_x = 20

    gh, gw = GLIDER_TEMPLATE.shape
    state[glider_y:glider_y+gh, glider_x:glider_x+gw] = GLIDER_TEMPLATE

    glider_start = (glider_y + gh//2, glider_x + gw//2)

    # Expected glider path: moves +1,+1 every 4 steps
    # Place rescue field relative to this path

    rescue_center = None

    if config.rescue_field != 'none':
        template = RESCUE_FIELDS[config.rescue_field]
        rh, rw = template.shape

        # Distance along path + lateral offset perpendicular
        # Path is diagonal, so distance=d means d*sqrt(2)/2 in each direction
        path_dist = config.distance * 4  # steps along path
        expected_y = glider_y + path_dist // 4
        expected_x = glider_x + path_dist // 4

        # Lateral offset (perpendicular to diagonal)
        lat_y = -config.lateral_offset
        lat_x = config.lateral_offset

        rescue_y = expected_y + lat_y
        rescue_x = expected_x + lat_x

        # Ensure in bounds
        rescue_y = max(5, min(config.grid_size - rh - 5, rescue_y))
        rescue_x = max(5, min(config.grid_size - rw - 5, rescue_x))

        state[rescue_y:rescue_y+rh, rescue_x:rescue_x+rw] = template
        rescue_center = (rescue_y + rh//2, rescue_x + rw//2)

    substrate.set_state(state)
    return substrate, glider_start, rescue_center


def run_single_experiment(config: ExperimentConfig) -> ExperimentResult:
    """Run a single rescue experiment and collect metrics."""

    substrate, glider_start, rescue_center = setup_experiment(config)

    # Tracking variables
    com_history = []
    velocity_history = []
    correlation_history = []
    mass_glider = []
    mass_rescue = []

    # Expected glider velocity (1 cell per 4 steps diagonally)
    expected_vy = 0.25  # cells per step
    expected_vx = 0.25

    # Tracking region follows expected glider path
    current_expected_y = glider_start[0]
    current_expected_x = glider_start[1]

    # Run simulation
    if config.depth == 1:
        # Standard CA
        for step in range(config.burn_in + config.measure_steps):
            state = substrate.get_state()

            # Update expected position
            current_expected_y = glider_start[0] + step * expected_vy
            current_expected_x = glider_start[1] + step * expected_vx

            # Define tracking region around expected position
            track_size = 20
            ty1 = max(0, int(current_expected_y) - track_size)
            ty2 = min(config.grid_size, int(current_expected_y) + track_size)
            tx1 = max(0, int(current_expected_x) - track_size)
            tx2 = min(config.grid_size, int(current_expected_x) + track_size)

            # Compute COM in tracking region
            com = compute_center_of_mass(state, (ty1, ty2, tx1, tx2))
            com_history.append(com)

            # Template correlation
            if not np.isnan(com[0]):
                corr, _ = best_template_match(state, com)
            else:
                corr = 0.0
            correlation_history.append(corr)

            # Velocity
            vel = estimate_velocity(com_history)
            velocity_history.append(vel)

            # Mass tracking
            mass_glider.append(np.sum(state[ty1:ty2, tx1:tx2]))

            if rescue_center:
                ry1 = max(0, rescue_center[0] - 10)
                ry2 = min(config.grid_size, rescue_center[0] + 10)
                rx1 = max(0, rescue_center[1] - 10)
                rx2 = min(config.grid_size, rescue_center[1] + 10)
                mass_rescue.append(np.sum(state[ry1:ry2, rx1:rx2]))
            else:
                mass_rescue.append(0)

            substrate.step()
    else:
        # Sticky dynamics
        engine = StickyEngine(substrate)
        engine.reset(seed=config.seed)

        effective_steps = (config.burn_in + config.measure_steps) * config.depth
        sample_interval = config.depth

        step_count = 0
        for t in range(effective_steps):
            if t % sample_interval == 0:
                state = substrate.get_state()

                current_expected_y = glider_start[0] + step_count * expected_vy
                current_expected_x = glider_start[1] + step_count * expected_vx

                track_size = 20
                ty1 = max(0, int(current_expected_y) - track_size)
                ty2 = min(config.grid_size, int(current_expected_y) + track_size)
                tx1 = max(0, int(current_expected_x) - track_size)
                tx2 = min(config.grid_size, int(current_expected_x) + track_size)

                com = compute_center_of_mass(state, (ty1, ty2, tx1, tx2))
                com_history.append(com)

                if not np.isnan(com[0]):
                    corr, _ = best_template_match(state, com)
                else:
                    corr = 0.0
                correlation_history.append(corr)

                vel = estimate_velocity(com_history)
                velocity_history.append(vel)

                mass_glider.append(np.sum(state[ty1:ty2, tx1:tx2]))

                if rescue_center:
                    ry1 = max(0, rescue_center[0] - 10)
                    ry2 = min(config.grid_size, rescue_center[0] + 10)
                    rx1 = max(0, rescue_center[1] - 10)
                    rx2 = min(config.grid_size, rescue_center[1] + 10)
                    mass_rescue.append(np.sum(state[ry1:ry2, rx1:rx2]))
                else:
                    mass_rescue.append(0)

                step_count += 1

            engine.step()

    # Classify outcome
    outcome = classify_outcome(
        com_history, velocity_history, correlation_history,
        mass_glider, expected_vy, expected_vx, config.burn_in
    )

    # Final metrics (from measurement period only)
    final_vel = velocity_history[-1] if velocity_history else (np.nan, np.nan)
    final_corr = np.mean(correlation_history[-20:]) if len(correlation_history) >= 20 else 0.0

    return ExperimentResult(
        config=config,
        outcome=outcome,
        com_history=com_history,
        velocity_history=velocity_history,
        correlation_history=correlation_history,
        final_velocity=final_vel,
        final_correlation=final_corr,
        mass_in_glider_region=mass_glider,
        mass_in_rescue_region=mass_rescue
    )


def classify_outcome(com_history, velocity_history, correlation_history,
                     mass_history, expected_vy, expected_vx, burn_in) -> Outcome:
    """
    Classify the outcome based on metrics.

    ALIVE: template match + correct velocity + sustained drift
    CAPTURED: mass persists but as static/periodic (no drift)
    ERASED: mass absorbed or dispersed
    """

    # Use only measurement period (after burn_in)
    if len(com_history) <= burn_in:
        return Outcome.UNKNOWN

    meas_com = com_history[burn_in:]
    meas_vel = velocity_history[burn_in:]
    meas_corr = correlation_history[burn_in:]
    meas_mass = mass_history[burn_in:]

    # Check if mass persists
    final_mass = np.mean(meas_mass[-20:]) if len(meas_mass) >= 20 else 0
    has_mass = final_mass > 2  # At least a few cells

    if not has_mass:
        return Outcome.ERASED

    # Check velocity
    valid_vels = [(vy, vx) for vy, vx in meas_vel if not np.isnan(vy)]
    if len(valid_vels) < 10:
        return Outcome.ERASED

    mean_vy = np.mean([v[0] for v in valid_vels[-20:]])
    mean_vx = np.mean([v[1] for v in valid_vels[-20:]])

    # Glider should have velocity ~0.25 in each direction
    vel_tolerance = 0.15
    correct_velocity = (abs(mean_vy - expected_vy) < vel_tolerance and
                       abs(mean_vx - expected_vx) < vel_tolerance)

    # Check template correlation
    mean_corr = np.mean(meas_corr[-20:]) if len(meas_corr) >= 20 else 0
    good_correlation = mean_corr > 0.6

    # Check for sustained drift
    valid_coms = [(y, x) for y, x in meas_com if not np.isnan(y)]
    if len(valid_coms) >= 20:
        early = valid_coms[:10]
        late = valid_coms[-10:]
        drift_y = np.mean([p[0] for p in late]) - np.mean([p[0] for p in early])
        drift_x = np.mean([p[1] for p in late]) - np.mean([p[1] for p in early])
        has_drift = abs(drift_y) > 5 or abs(drift_x) > 5
    else:
        has_drift = False

    # Classification
    if correct_velocity and good_correlation and has_drift:
        return Outcome.ALIVE
    elif has_mass and not has_drift:
        return Outcome.CAPTURED
    elif has_mass:
        return Outcome.CAPTURED  # Has mass but wrong velocity
    else:
        return Outcome.ERASED


# =============================================================================
# MAIN EXPERIMENT
# =============================================================================

def run_control_experiments(depths: List[int], num_trials: int = 5) -> Dict:
    """Run control experiments: glider alone and rescue fields alone."""

    print("="*70)
    print("CONTROL EXPERIMENTS")
    print("="*70)

    results = {
        'glider_alone': {},
        'rescue_alone': {}
    }

    # Control 1: Glider alone
    print("\n--- Glider Alone ---")
    for depth in depths:
        outcomes = []
        for trial in range(num_trials):
            config = ExperimentConfig(
                rescue_field='none',
                distance=0,
                lateral_offset=0,
                rescue_phase=0,
                depth=depth,
                seed=42 + trial
            )
            result = run_single_experiment(config)
            outcomes.append(result.outcome.value)

        alive_rate = outcomes.count('alive') / len(outcomes)
        results['glider_alone'][depth] = {
            'alive_rate': alive_rate,
            'outcomes': outcomes
        }
        print(f"  d={depth:2d}: {alive_rate:.0%} alive")

    # Control 2: Rescue fields alone
    print("\n--- Rescue Fields Alone ---")
    for field_name in ['block', 'blinker', 'beacon']:
        print(f"\n  {field_name}:")
        results['rescue_alone'][field_name] = {}

        for depth in depths:
            # Run substrate with just the rescue field
            substrate = SubstrateLife(80, 80)
            state = np.zeros((80, 80), dtype=np.uint8)
            template = RESCUE_FIELDS[field_name]
            h, w = template.shape
            state[35:35+h, 35:35+w] = template
            substrate.set_state(state)

            # Run for 200 steps
            if depth == 1:
                for _ in range(200):
                    substrate.step()
            else:
                engine = StickyEngine(substrate)
                engine.reset(seed=42)
                for _ in range(200 * depth):
                    engine.step()

            final_mass = np.sum(substrate.get_state()[30:50, 30:50])
            survived = final_mass > 0
            results['rescue_alone'][field_name][depth] = survived
            print(f"    d={depth:2d}: {'survived' if survived else 'died'}")

    return results


def run_rescue_sweep(depths: List[int], distances: List[int],
                     offsets: List[int], num_trials: int = 3) -> Dict:
    """Run the main rescue field sweep."""

    print("\n" + "="*70)
    print("RESCUE FIELD SWEEP")
    print("="*70)

    results = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))

    rescue_fields = ['block', 'blinker', 'beacon']

    total_configs = len(rescue_fields) * len(depths) * len(distances) * len(offsets) * num_trials
    config_count = 0

    for field_name in rescue_fields:
        field_type = RESCUE_TYPES[field_name]
        print(f"\n--- {field_name} ({field_type}) ---")

        for depth in depths:
            for distance in distances:
                for offset in offsets:
                    for trial in range(num_trials):
                        config_count += 1

                        config = ExperimentConfig(
                            rescue_field=field_name,
                            distance=distance,
                            lateral_offset=offset,
                            rescue_phase=0,
                            depth=depth,
                            seed=42 + trial + depth * 100 + distance * 10
                        )

                        result = run_single_experiment(config)

                        key = (field_name, depth, distance, offset)
                        results[field_name][(depth, distance, offset)][trial] = {
                            'outcome': result.outcome.value,
                            'final_velocity': result.final_velocity,
                            'final_correlation': result.final_correlation
                        }

            # Progress update
            field_results = results[field_name]
            alive_count = sum(1 for k, trials in field_results.items()
                            if k[0] == depth
                            for t, r in trials.items()
                            if r['outcome'] == 'alive')
            total_at_depth = sum(1 for k, trials in field_results.items()
                                if k[0] == depth
                                for t in trials.keys())
            if total_at_depth > 0:
                print(f"  d={depth:2d}: {alive_count}/{total_at_depth} alive")

    return dict(results)


def analyze_results(control_results: Dict, sweep_results: Dict) -> Dict:
    """Analyze results and compute summary statistics."""

    print("\n" + "="*70)
    print("RESULTS ANALYSIS")
    print("="*70)

    analysis = {
        'baseline_survival': {},
        'rescue_effect': {},
        'best_conditions': [],
        'shepherding_found': False
    }

    # Baseline (glider alone)
    print("\n--- Baseline Glider Survival ---")
    for depth, data in control_results['glider_alone'].items():
        analysis['baseline_survival'][depth] = data['alive_rate']
        print(f"  d={depth:2d}: {data['alive_rate']:.0%}")

    # Rescue effect by field type
    print("\n--- Rescue Effect by Field Type ---")

    for field_name in ['block', 'blinker', 'beacon']:
        print(f"\n  {field_name}:")
        field_data = sweep_results.get(field_name, {})

        by_depth = defaultdict(list)
        for (depth, distance, offset), trials in field_data.items():
            for trial_id, trial_data in trials.items():
                by_depth[depth].append(trial_data['outcome'])

        analysis['rescue_effect'][field_name] = {}
        for depth in sorted(by_depth.keys()):
            outcomes = by_depth[depth]
            alive = outcomes.count('alive')
            captured = outcomes.count('captured')
            erased = outcomes.count('erased')
            total = len(outcomes)

            baseline = analysis['baseline_survival'].get(depth, 0)
            rescue_rate = alive / total if total > 0 else 0

            analysis['rescue_effect'][field_name][depth] = {
                'alive': alive / total if total > 0 else 0,
                'captured': captured / total if total > 0 else 0,
                'erased': erased / total if total > 0 else 0,
                'rescue_delta': rescue_rate - baseline
            }

            print(f"    d={depth:2d}: alive={alive}/{total} ({alive/total:.0%}), "
                  f"captured={captured}, erased={erased}, "
                  f"delta={rescue_rate - baseline:+.0%}")

            # Check for shepherding
            if rescue_rate > baseline + 0.2:
                analysis['shepherding_found'] = True
                analysis['best_conditions'].append({
                    'field': field_name,
                    'depth': depth,
                    'rescue_rate': rescue_rate,
                    'baseline': baseline,
                    'delta': rescue_rate - baseline
                })

    return analysis


def visualize_results(control_results: Dict, sweep_results: Dict, analysis: Dict):
    """Create visualizations."""

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # Plot 1: Baseline vs Rescue survival by depth
    ax1 = axes[0, 0]

    depths = sorted(analysis['baseline_survival'].keys())
    baseline = [analysis['baseline_survival'][d] for d in depths]

    ax1.plot(depths, baseline, 'ko-', linewidth=2, markersize=10, label='Glider alone')

    colors = {'block': 'green', 'blinker': 'blue', 'beacon': 'orange'}
    for field_name, field_data in analysis['rescue_effect'].items():
        rescue_rates = [field_data.get(d, {}).get('alive', 0) for d in depths]
        ax1.plot(depths, rescue_rates, 'o-', color=colors[field_name],
                 linewidth=2, markersize=8, label=f'With {field_name}')

    ax1.set_xlabel('Confirmation Depth')
    ax1.set_ylabel('Glider Survival Rate')
    ax1.set_title('Glider Survival: Alone vs With Rescue Field')
    ax1.set_xscale('log', base=2)
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(-0.1, 1.1)

    # Plot 2: Outcome distribution by field type
    ax2 = axes[0, 1]

    field_names = ['block', 'blinker', 'beacon']
    x = np.arange(len(field_names))
    width = 0.25

    # Aggregate across all depths
    alive_rates = []
    captured_rates = []
    erased_rates = []

    for field in field_names:
        field_data = analysis['rescue_effect'].get(field, {})
        all_alive = np.mean([d.get('alive', 0) for d in field_data.values()])
        all_captured = np.mean([d.get('captured', 0) for d in field_data.values()])
        all_erased = np.mean([d.get('erased', 0) for d in field_data.values()])
        alive_rates.append(all_alive)
        captured_rates.append(all_captured)
        erased_rates.append(all_erased)

    ax2.bar(x - width, alive_rates, width, label='Alive', color='green', alpha=0.7)
    ax2.bar(x, captured_rates, width, label='Captured', color='orange', alpha=0.7)
    ax2.bar(x + width, erased_rates, width, label='Erased', color='red', alpha=0.7)

    ax2.set_xlabel('Rescue Field Type')
    ax2.set_ylabel('Rate')
    ax2.set_title('Outcome Distribution by Rescue Field')
    ax2.set_xticks(x)
    ax2.set_xticklabels(field_names)
    ax2.legend()
    ax2.set_ylim(0, 1)

    # Plot 3: Rescue delta (improvement over baseline)
    ax3 = axes[1, 0]

    for field_name, field_data in analysis['rescue_effect'].items():
        deltas = [field_data.get(d, {}).get('rescue_delta', 0) for d in depths]
        ax3.plot(depths, deltas, 'o-', color=colors[field_name],
                 linewidth=2, markersize=8, label=field_name)

    ax3.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
    ax3.set_xlabel('Confirmation Depth')
    ax3.set_ylabel('Rescue Effect (vs baseline)')
    ax3.set_title('Rescue Delta: Survival Improvement Over Baseline')
    ax3.set_xscale('log', base=2)
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # Plot 4: Summary verdict
    ax4 = axes[1, 1]
    ax4.axis('off')

    verdict_text = "PHASE D RESULTS\n" + "="*40 + "\n\n"

    if analysis['shepherding_found']:
        verdict_text += "SHEPHERDING DETECTED!\n\n"
        verdict_text += "Best conditions:\n"
        for cond in analysis['best_conditions'][:3]:
            verdict_text += f"  {cond['field']} @ d={cond['depth']}: "
            verdict_text += f"{cond['rescue_rate']:.0%} vs {cond['baseline']:.0%} baseline\n"
        verdict_text += "\nConclusion: Basins can export stability\n"
        verdict_text += "to nearby trajectories (composable)."
    else:
        verdict_text += "NO SHEPHERDING DETECTED\n\n"
        verdict_text += "All gliders either:\n"
        verdict_text += "  - Died (erased)\n"
        verdict_text += "  - Converted to static/periodic (captured)\n\n"
        verdict_text += "Conclusion: Basins are INTRINSIC only.\n"
        verdict_text += "Trajectories cannot be stabilized,\n"
        verdict_text += "only converted or erased."

    ax4.text(0.1, 0.9, verdict_text, transform=ax4.transAxes, fontsize=11,
             verticalalignment='top', fontfamily='monospace',
             bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.8))

    plt.tight_layout()
    plt.savefig('glider_rescue_results.png', dpi=150, bbox_inches='tight')
    print("\nSaved: glider_rescue_results.png")
    plt.close()


def run_phase_d():
    """Run the complete Phase D experiment."""

    print("="*70)
    print("PHASE D: GLIDER RESCUE EXPERIMENT")
    print("="*70)

    depths = [1, 2, 4, 8, 16, 32]
    distances = [2, 4, 8, 16]
    offsets = [-4, 0, 4]

    # Run controls
    control_results = run_control_experiments(depths, num_trials=5)

    # Run rescue sweep
    sweep_results = run_rescue_sweep(depths, distances, offsets, num_trials=3)

    # Analyze
    analysis = analyze_results(control_results, sweep_results)

    # Visualize
    visualize_results(control_results, sweep_results, analysis)

    # Save results
    save_data = {
        'control': {
            'glider_alone': control_results['glider_alone'],
            'rescue_alone': {k: {str(d): v for d, v in data.items()}
                           for k, data in control_results['rescue_alone'].items()}
        },
        'analysis': {
            'baseline_survival': {str(k): v for k, v in analysis['baseline_survival'].items()},
            'rescue_effect': {
                field: {str(d): data for d, data in field_data.items()}
                for field, field_data in analysis['rescue_effect'].items()
            },
            'shepherding_found': analysis['shepherding_found'],
            'best_conditions': analysis['best_conditions']
        }
    }

    with open('glider_rescue_data.json', 'w') as f:
        json.dump(save_data, f, indent=2, default=str)
    print("\nSaved: glider_rescue_data.json")

    return control_results, sweep_results, analysis


if __name__ == "__main__":
    control_results, sweep_results, analysis = run_phase_d()

    print("\n" + "="*70)
    print("FINAL VERDICT")
    print("="*70)

    if analysis['shepherding_found']:
        print("\nSHEPHERDING EXISTS!")
        print("Basins of attraction are COMPOSABLE.")
        print("A strong basin can stabilize nearby trajectories.")
    else:
        print("\nNO SHEPHERDING FOUND.")
        print("Basins of attraction are INTRINSIC only.")
        print("Trajectories (gliders) cannot be stabilized by nearby basins.")
        print("They can only be erased or captured (converted).")
