"""
Phase D: Glider Rescue Experiment (Streamlined Version)
========================================================
Reduced parameter space for faster execution while maintaining key tests.
"""

import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import Dict, List, Tuple
from enum import Enum
import json
from collections import defaultdict

from temporal_invariants import SubstrateLife, StickyEngine


# =============================================================================
# TEMPLATES
# =============================================================================

GLIDER_TEMPLATE = np.array([
    [0, 1, 0],
    [0, 0, 1],
    [1, 1, 1]
], dtype=np.uint8)

GLIDER_PHASES = [
    np.array([[0,1,0],[0,0,1],[1,1,1]], dtype=np.uint8),
    np.array([[1,0,0],[1,0,1],[1,1,0]], dtype=np.uint8),
    np.array([[1,1,1],[1,0,0],[0,1,0]], dtype=np.uint8),
    np.array([[0,1,1],[1,0,1],[0,0,1]], dtype=np.uint8),
]

RESCUE_FIELDS = {
    'block': np.array([[1,1],[1,1]], dtype=np.uint8),
    'blinker': np.array([[1,1,1]], dtype=np.uint8),
    'beacon': np.array([[1,1,0,0],[1,1,0,0],[0,0,1,1],[0,0,1,1]], dtype=np.uint8),
}


class Outcome(Enum):
    ALIVE = "alive"
    CAPTURED = "captured"
    ERASED = "erased"


# =============================================================================
# CORE FUNCTIONS
# =============================================================================

def compute_com(state, region=None):
    """Center of mass in region."""
    if region:
        y1, y2, x1, x2 = region
        sub = state[y1:y2, x1:x2]
        oy, ox = y1, x1
    else:
        sub = state
        oy, ox = 0, 0

    mass = np.sum(sub)
    if mass == 0:
        return (np.nan, np.nan)

    ys, xs = np.where(sub > 0)
    return (np.mean(ys) + oy, np.mean(xs) + ox)


def template_match(state, template, cy, cx):
    """Best correlation with template near center."""
    th, tw = template.shape
    best = 0.0

    for dy in range(-3, 4):
        for dx in range(-3, 4):
            y1, x1 = int(cy) - th//2 + dy, int(cx) - tw//2 + dx
            y2, x2 = y1 + th, x1 + tw

            if y1 < 0 or x1 < 0 or y2 > state.shape[0] or x2 > state.shape[1]:
                continue

            region = state[y1:y2, x1:x2]
            if region.shape != template.shape:
                continue

            rf = region.flatten().astype(float)
            tf = template.flatten().astype(float)

            if np.std(rf) > 0 and np.std(tf) > 0:
                corr = np.corrcoef(rf, tf)[0, 1]
                best = max(best, corr)

    return best


def best_phase_match(state, cy, cx):
    """Find best glider phase match."""
    best_corr = 0.0
    for template in GLIDER_PHASES:
        corr = template_match(state, template, cy, cx)
        best_corr = max(best_corr, corr)
    return best_corr


def run_experiment(rescue_field, distance, depth, grid_size=100, steps=150, seed=42):
    """Run single rescue experiment."""

    substrate = SubstrateLife(grid_size, grid_size)
    state = np.zeros((grid_size, grid_size), dtype=np.uint8)

    # Place glider
    gy, gx = 15, 15
    gh, gw = GLIDER_TEMPLATE.shape
    state[gy:gy+gh, gx:gx+gw] = GLIDER_TEMPLATE

    # Place rescue field ahead of glider path
    if rescue_field != 'none':
        template = RESCUE_FIELDS[rescue_field]
        rh, rw = template.shape
        # Position along diagonal path
        ry = gy + distance
        rx = gx + distance + 5  # Slight offset
        state[ry:ry+rh, rx:rx+rw] = template

    substrate.set_state(state)

    # Track glider
    com_history = []
    corr_history = []

    exp_vy, exp_vx = 0.25, 0.25  # Glider velocity

    if depth == 1:
        for step in range(steps):
            s = substrate.get_state()

            # Expected position
            ey = gy + step * exp_vy + gh/2
            ex = gx + step * exp_vx + gw/2

            # Track region
            track = 15
            ty1 = max(0, int(ey) - track)
            ty2 = min(grid_size, int(ey) + track)
            tx1 = max(0, int(ex) - track)
            tx2 = min(grid_size, int(ex) + track)

            com = compute_com(s, (ty1, ty2, tx1, tx2))
            com_history.append(com)

            if not np.isnan(com[0]):
                corr = best_phase_match(s, com[0], com[1])
            else:
                corr = 0.0
            corr_history.append(corr)

            substrate.step()
    else:
        engine = StickyEngine(substrate)
        engine.reset(seed=seed)

        eff_steps = steps * depth
        step_count = 0

        for t in range(eff_steps):
            if t % depth == 0:
                s = substrate.get_state()

                ey = gy + step_count * exp_vy + gh/2
                ex = gx + step_count * exp_vx + gw/2

                track = 15
                ty1 = max(0, int(ey) - track)
                ty2 = min(grid_size, int(ey) + track)
                tx1 = max(0, int(ex) - track)
                tx2 = min(grid_size, int(ex) + track)

                com = compute_com(s, (ty1, ty2, tx1, tx2))
                com_history.append(com)

                if not np.isnan(com[0]):
                    corr = best_phase_match(s, com[0], com[1])
                else:
                    corr = 0.0
                corr_history.append(corr)

                step_count += 1

            engine.step()

    # Classify outcome
    burn = 30
    if len(com_history) <= burn:
        return Outcome.ERASED, 0.0, 0.0

    meas_com = com_history[burn:]
    meas_corr = corr_history[burn:]

    # Check for valid positions
    valid_coms = [(y, x) for y, x in meas_com if not np.isnan(y)]

    if len(valid_coms) < 10:
        return Outcome.ERASED, 0.0, 0.0

    # Check drift
    early = valid_coms[:10]
    late = valid_coms[-10:]
    drift_y = np.mean([p[0] for p in late]) - np.mean([p[0] for p in early])
    drift_x = np.mean([p[1] for p in late]) - np.mean([p[1] for p in early])
    has_drift = abs(drift_y) > 3 or abs(drift_x) > 3

    # Check correlation
    mean_corr = np.mean(meas_corr[-20:]) if len(meas_corr) >= 20 else 0
    good_corr = mean_corr > 0.5

    # Check velocity
    if len(valid_coms) >= 20:
        times = np.arange(len(valid_coms[-20:]))
        ys = [p[0] for p in valid_coms[-20:]]
        xs = [p[1] for p in valid_coms[-20:]]
        vy = np.polyfit(times, ys, 1)[0] if len(set(ys)) > 1 else 0
        vx = np.polyfit(times, xs, 1)[0] if len(set(xs)) > 1 else 0
        correct_vel = abs(vy - exp_vy) < 0.15 and abs(vx - exp_vx) < 0.15
    else:
        correct_vel = False
        vy, vx = 0, 0

    # Classify
    if has_drift and good_corr and correct_vel:
        outcome = Outcome.ALIVE
    elif len(valid_coms) > 5:  # Some mass persists
        outcome = Outcome.CAPTURED
    else:
        outcome = Outcome.ERASED

    return outcome, mean_corr, (vy + vx) / 2


def run_phase_d_fast():
    """Run streamlined Phase D experiment."""

    print("="*70)
    print("PHASE D: GLIDER RESCUE EXPERIMENT")
    print("="*70)

    depths = [1, 2, 4, 8, 16]
    distances = [5, 10, 20]
    rescue_types = ['none', 'block', 'blinker', 'beacon']
    n_trials = 5

    results = defaultdict(lambda: defaultdict(list))

    # Run experiments
    for rescue in rescue_types:
        print(f"\n--- {rescue if rescue != 'none' else 'Glider Alone'} ---")

        for depth in depths:
            outcomes = []
            for dist in distances if rescue != 'none' else [0]:
                for trial in range(n_trials):
                    outcome, corr, vel = run_experiment(
                        rescue, dist, depth,
                        seed=42 + trial + depth*100 + dist*10
                    )
                    outcomes.append(outcome.value)
                    results[rescue][(depth, dist)].append({
                        'outcome': outcome.value,
                        'corr': corr,
                        'vel': vel
                    })

            alive = outcomes.count('alive')
            captured = outcomes.count('captured')
            erased = outcomes.count('erased')
            total = len(outcomes)
            print(f"  d={depth:2d}: alive={alive}/{total}, captured={captured}, erased={erased}")

    # Analysis
    print("\n" + "="*70)
    print("ANALYSIS")
    print("="*70)

    # Baseline
    baseline = {}
    print("\nBaseline (glider alone):")
    for depth in depths:
        data = results['none'][(depth, 0)]
        alive_rate = sum(1 for d in data if d['outcome'] == 'alive') / len(data)
        baseline[depth] = alive_rate
        print(f"  d={depth:2d}: {alive_rate:.0%} alive")

    # Rescue effect
    print("\nRescue effect by type:")
    rescue_effect = {}

    for rescue in ['block', 'blinker', 'beacon']:
        print(f"\n  {rescue}:")
        rescue_effect[rescue] = {}

        for depth in depths:
            all_outcomes = []
            for dist in distances:
                all_outcomes.extend([d['outcome'] for d in results[rescue][(depth, dist)]])

            alive_rate = all_outcomes.count('alive') / len(all_outcomes) if all_outcomes else 0
            delta = alive_rate - baseline[depth]
            rescue_effect[rescue][depth] = {
                'alive': alive_rate,
                'delta': delta
            }
            print(f"    d={depth:2d}: {alive_rate:.0%} alive (delta: {delta:+.0%})")

    # Check for shepherding
    print("\n" + "="*70)
    print("VERDICT")
    print("="*70)

    shepherding_found = False
    best_delta = 0
    best_condition = None

    for rescue in ['block', 'blinker', 'beacon']:
        for depth in depths:
            delta = rescue_effect[rescue][depth]['delta']
            if delta > best_delta:
                best_delta = delta
                best_condition = (rescue, depth)
            if delta > 0.2:  # Significant improvement
                shepherding_found = True

    if shepherding_found:
        print(f"\nSHEPHERDING DETECTED!")
        print(f"Best condition: {best_condition[0]} at d={best_condition[1]}")
        print(f"Improvement over baseline: {best_delta:+.0%}")
        print("\nConclusion: Basins CAN export stability to trajectories.")
    else:
        print(f"\nNO SIGNIFICANT SHEPHERDING")
        print(f"Best improvement: {best_delta:+.0%} ({best_condition})")
        print("\nConclusion: Basins appear to be INTRINSIC.")
        print("Gliders are either erased or captured, not rescued.")

    # Visualize
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Plot 1: Survival curves
    ax1 = axes[0]
    ax1.plot(depths, [baseline[d] for d in depths], 'ko-', linewidth=2,
             markersize=10, label='Glider alone')

    colors = {'block': 'green', 'blinker': 'blue', 'beacon': 'orange'}
    for rescue in ['block', 'blinker', 'beacon']:
        rates = [rescue_effect[rescue][d]['alive'] for d in depths]
        ax1.plot(depths, rates, 'o-', color=colors[rescue], linewidth=2,
                 markersize=8, label=f'With {rescue}')

    ax1.set_xlabel('Confirmation Depth')
    ax1.set_ylabel('Glider Survival Rate')
    ax1.set_title('Glider Survival: Baseline vs With Rescue Field')
    ax1.set_xscale('log', base=2)
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(-0.1, 1.1)

    # Plot 2: Rescue delta
    ax2 = axes[1]
    for rescue in ['block', 'blinker', 'beacon']:
        deltas = [rescue_effect[rescue][d]['delta'] for d in depths]
        ax2.plot(depths, deltas, 'o-', color=colors[rescue], linewidth=2,
                 markersize=8, label=rescue)

    ax2.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
    ax2.axhline(y=0.2, color='red', linestyle=':', alpha=0.5, label='Significance threshold')
    ax2.set_xlabel('Confirmation Depth')
    ax2.set_ylabel('Rescue Effect (vs baseline)')
    ax2.set_title('Rescue Delta: Does Basin Help?')
    ax2.set_xscale('log', base=2)
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('glider_rescue_results.png', dpi=150, bbox_inches='tight')
    print("\nSaved: glider_rescue_results.png")
    plt.close()

    # Save data
    save_data = {
        'baseline': {str(k): v for k, v in baseline.items()},
        'rescue_effect': {
            rescue: {str(d): data for d, data in depths_data.items()}
            for rescue, depths_data in rescue_effect.items()
        },
        'shepherding_found': shepherding_found,
        'best_delta': best_delta,
        'best_condition': best_condition
    }

    with open('glider_rescue_data.json', 'w') as f:
        json.dump(save_data, f, indent=2)
    print("Saved: glider_rescue_data.json")

    return results, baseline, rescue_effect, shepherding_found


if __name__ == "__main__":
    results, baseline, rescue_effect, shepherding_found = run_phase_d_fast()
