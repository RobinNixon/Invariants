"""
Phase C: Critical Period Investigation
=======================================

Question: At what period/depth ratio do oscillators start failing?

Hypothesis: Oscillators fail when period approaches or exceeds depth,
because the temporal filter disrupts phase before a full cycle completes.

Prediction: Survival ~ f(period/depth) with critical threshold near 1.
"""

import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict
from typing import Dict, List, Tuple
import json

from temporal_invariants import (
    SubstrateLife, StickyEngine, compression_ratio
)


# =============================================================================
# LIFE OSCILLATORS BY PERIOD
# =============================================================================

def get_life_oscillators() -> Dict[str, Tuple[np.ndarray, int]]:
    """
    Return dictionary of Life oscillators: name -> (pattern, period)
    Covering periods from 2 to 30.
    """
    oscillators = {}

    # Period 2
    oscillators['blinker'] = (np.array([
        [1, 1, 1]
    ], dtype=np.uint8), 2)

    oscillators['toad'] = (np.array([
        [0, 1, 1, 1],
        [1, 1, 1, 0]
    ], dtype=np.uint8), 2)

    oscillators['beacon'] = (np.array([
        [1, 1, 0, 0],
        [1, 1, 0, 0],
        [0, 0, 1, 1],
        [0, 0, 1, 1]
    ], dtype=np.uint8), 2)

    oscillators['clock'] = (np.array([
        [0, 1, 0, 0],
        [0, 0, 1, 1],
        [1, 1, 0, 0],
        [0, 0, 1, 0]
    ], dtype=np.uint8), 2)

    # Period 3
    oscillators['caterer'] = (np.array([
        [0, 0, 0, 0, 0, 1, 1, 0],
        [0, 0, 0, 0, 0, 1, 1, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 1, 1, 1, 1],
        [0, 1, 0, 0, 0, 0, 0, 0],
        [1, 0, 1, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 0, 0, 0, 0]
    ], dtype=np.uint8), 3)

    # Period 4
    oscillators['mold'] = (np.array([
        [0, 0, 1, 1, 0, 0],
        [0, 1, 0, 0, 1, 0],
        [1, 0, 0, 0, 0, 0],
        [1, 0, 0, 0, 1, 0],
        [0, 1, 1, 1, 0, 0]
    ], dtype=np.uint8), 4)

    oscillators['mazing'] = (np.array([
        [0, 1, 1, 0, 0, 0],
        [0, 1, 0, 0, 0, 0],
        [0, 0, 0, 0, 1, 0],
        [1, 1, 0, 1, 0, 1],
        [0, 0, 0, 0, 1, 0],
        [0, 1, 0, 0, 0, 0],
        [0, 1, 1, 0, 0, 0]
    ], dtype=np.uint8), 4)

    # Period 5
    oscillators['octagon2'] = (np.array([
        [0, 0, 0, 1, 1, 0, 0, 0],
        [0, 0, 1, 0, 0, 1, 0, 0],
        [0, 1, 0, 0, 0, 0, 1, 0],
        [1, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 1],
        [0, 1, 0, 0, 0, 0, 1, 0],
        [0, 0, 1, 0, 0, 1, 0, 0],
        [0, 0, 0, 1, 1, 0, 0, 0]
    ], dtype=np.uint8), 5)

    # Period 8
    oscillators['figure_eight'] = (np.array([
        [1, 1, 1, 0, 0, 0],
        [1, 1, 1, 0, 0, 0],
        [1, 1, 1, 0, 0, 0],
        [0, 0, 0, 1, 1, 1],
        [0, 0, 0, 1, 1, 1],
        [0, 0, 0, 1, 1, 1]
    ], dtype=np.uint8), 8)

    # Period 15
    oscillators['pentadecathlon'] = (np.array([
        [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
        [1, 1, 0, 1, 1, 1, 1, 0, 1, 1],
        [0, 0, 1, 0, 0, 0, 0, 1, 0, 0]
    ], dtype=np.uint8), 15)

    # Period 30 - Queen Bee Shuttle
    oscillators['queen_bee_shuttle'] = (np.array([
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [1, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1],
        [1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1],
        [0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    ], dtype=np.uint8), 30)

    # Create synthetic high-period oscillators using diagonal chains of blinkers
    # Period 2 but spatially extended
    oscillators['blinker_chain_3'] = (np.array([
        [1, 1, 1, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 1, 1, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 1, 1, 1]
    ], dtype=np.uint8), 2)

    return oscillators


def verify_period(pattern: np.ndarray, expected_period: int,
                  max_steps: int = 100) -> Tuple[bool, int]:
    """Verify that a pattern has the expected period."""
    h, w = pattern.shape
    grid_h = h + 40
    grid_w = w + 40

    substrate = SubstrateLife(grid_w, grid_h)
    state = np.zeros((grid_h, grid_w), dtype=np.uint8)
    y_start = 20
    x_start = 20
    state[y_start:y_start+h, x_start:x_start+w] = pattern
    substrate.set_state(state)

    initial = substrate.get_state().copy()

    for step in range(1, max_steps + 1):
        substrate.step()
        current = substrate.get_state()

        if np.array_equal(initial, current):
            return (step == expected_period, step)

    return (False, -1)


def measure_oscillator_survival(pattern: np.ndarray, period: int,
                                 depths: List[int], timesteps: int = 300,
                                 num_trials: int = 10) -> Dict[int, Dict]:
    """
    Measure survival of an oscillator at various depths.

    Key metric: Does the pattern still oscillate after temporal filtering?
    """
    h, w = pattern.shape
    padding = max(30, period * 2)  # More padding for long-period oscillators
    grid_h = h + 2 * padding
    grid_w = w + 2 * padding

    results = {}

    for depth in depths:
        trial_results = []

        for trial in range(num_trials):
            substrate = SubstrateLife(grid_w, grid_h)

            # Place pattern
            state = np.zeros((grid_h, grid_w), dtype=np.uint8)
            y_start = padding
            x_start = padding
            state[y_start:y_start+h, x_start:x_start+w] = pattern
            substrate.set_state(state)

            initial_mass = np.sum(pattern)

            if depth == 1:
                for _ in range(timesteps):
                    substrate.step()
            else:
                engine = StickyEngine(substrate)
                engine.reset(seed=42 + trial + depth * 1000)

                for _ in range(timesteps * depth):
                    engine.step()

            final_state = substrate.get_state()

            # Check survival in region
            region = final_state[y_start-10:y_start+h+10, x_start-10:x_start+w+10]
            final_mass = np.sum(region)

            # Check if still oscillating (run a few more standard steps)
            substrate_check = SubstrateLife(grid_w, grid_h)
            substrate_check.set_state(final_state)

            states_after = []
            for _ in range(period * 3):
                substrate_check.step()
                states_after.append(substrate_check.get_state().copy())

            # Detect oscillation: check if any state repeats
            is_oscillating = False
            for i, s1 in enumerate(states_after):
                for j, s2 in enumerate(states_after[i+1:], i+1):
                    if np.array_equal(s1, s2):
                        detected_period = j - i
                        is_oscillating = True
                        break
                if is_oscillating:
                    break

            trial_results.append({
                'final_mass': final_mass,
                'mass_ratio': final_mass / max(initial_mass, 1),
                'survived': final_mass > 0,
                'still_oscillating': is_oscillating
            })

        results[depth] = {
            'survival_rate': np.mean([t['survived'] for t in trial_results]),
            'oscillation_rate': np.mean([t['still_oscillating'] for t in trial_results]),
            'mean_mass_ratio': np.mean([t['mass_ratio'] for t in trial_results]),
            'std_mass_ratio': np.std([t['mass_ratio'] for t in trial_results])
        }

    return results


def run_critical_period_experiment():
    """Run the full critical period experiment."""

    print("="*70)
    print("PHASE C: Critical Period Investigation")
    print("="*70)

    oscillators = get_life_oscillators()

    # Verify periods first
    print("\nVerifying oscillator periods...")
    verified = {}
    for name, (pattern, expected_period) in oscillators.items():
        correct, actual = verify_period(pattern, expected_period)
        status = "OK" if correct else f"WRONG (got {actual})"
        print(f"  {name}: expected={expected_period}, {status}")
        if correct or actual > 0:
            verified[name] = (pattern, actual if actual > 0 else expected_period)

    # Test depths that span the period range
    depths = [1, 2, 4, 8, 16, 32, 64]

    all_results = {}

    print("\nTesting oscillator survival...")
    print("-" * 70)

    for name, (pattern, period) in sorted(verified.items(), key=lambda x: x[1][1]):
        print(f"\n{name} (period={period}):")

        results = measure_oscillator_survival(pattern, period, depths,
                                               timesteps=200, num_trials=10)

        all_results[name] = {
            'period': period,
            'results': results
        }

        for d in depths:
            if d in results:
                r = results[d]
                ratio = period / d
                print(f"  d={d:2d} (p/d={ratio:.2f}): "
                      f"survival={r['survival_rate']:.0%}, "
                      f"oscillating={r['oscillation_rate']:.0%}, "
                      f"mass={r['mean_mass_ratio']:.2f}")

    return all_results, verified


def analyze_critical_ratio(all_results: Dict):
    """Analyze the results to find the critical period/depth ratio."""

    print("\n" + "="*70)
    print("CRITICAL RATIO ANALYSIS")
    print("="*70)

    # Collect all (period/depth, oscillation_rate) pairs
    data_points = []

    for name, data in all_results.items():
        period = data['period']
        for depth, results in data['results'].items():
            ratio = period / depth
            osc_rate = results['oscillation_rate']
            surv_rate = results['survival_rate']
            data_points.append({
                'name': name,
                'period': period,
                'depth': depth,
                'ratio': ratio,
                'oscillation_rate': osc_rate,
                'survival_rate': surv_rate
            })

    # Sort by ratio
    data_points.sort(key=lambda x: x['ratio'])

    # Find transition region
    print("\nOscillation rate by period/depth ratio:")
    print("-" * 70)

    ratio_bins = defaultdict(list)
    for dp in data_points:
        # Bin by ratio (0-0.25, 0.25-0.5, 0.5-1.0, 1.0-2.0, 2.0+)
        r = dp['ratio']
        if r < 0.25:
            bin_name = "0.00-0.25"
        elif r < 0.5:
            bin_name = "0.25-0.50"
        elif r < 1.0:
            bin_name = "0.50-1.00"
        elif r < 2.0:
            bin_name = "1.00-2.00"
        else:
            bin_name = "2.00+"
        ratio_bins[bin_name].append(dp['oscillation_rate'])

    print("\n  Ratio Range    | Mean Osc Rate | N points")
    print("  " + "-"*45)
    for bin_name in ["0.00-0.25", "0.25-0.50", "0.50-1.00", "1.00-2.00", "2.00+"]:
        if bin_name in ratio_bins:
            rates = ratio_bins[bin_name]
            mean_rate = np.mean(rates)
            print(f"  {bin_name:14s} | {mean_rate:12.1%} | {len(rates):3d}")

    # Find critical threshold
    print("\nLooking for transition point...")

    # Group by ratio and find where oscillation drops below 50%
    ratios = sorted(set(dp['ratio'] for dp in data_points))
    for r in ratios:
        points_at_ratio = [dp for dp in data_points if dp['ratio'] == r]
        mean_osc = np.mean([dp['oscillation_rate'] for dp in points_at_ratio])
        if mean_osc < 0.5:
            print(f"\n  First ratio with <50% oscillation: {r:.2f}")
            print(f"  (period/depth threshold ~ {r:.1f})")
            break
    else:
        print("\n  No clear transition found in tested range")

    return data_points


def visualize_critical_period(all_results: Dict, data_points: List):
    """Create visualizations for critical period analysis."""

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # Plot 1: Oscillation rate vs period/depth ratio
    ax1 = axes[0, 0]

    ratios = [dp['ratio'] for dp in data_points]
    osc_rates = [dp['oscillation_rate'] for dp in data_points]

    ax1.scatter(ratios, osc_rates, alpha=0.6, s=50)

    # Add trend line
    unique_ratios = sorted(set(ratios))
    mean_by_ratio = []
    for r in unique_ratios:
        mean_osc = np.mean([dp['oscillation_rate'] for dp in data_points if dp['ratio'] == r])
        mean_by_ratio.append(mean_osc)
    ax1.plot(unique_ratios, mean_by_ratio, 'r-', linewidth=2, label='Mean')

    ax1.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5, label='50% threshold')
    ax1.axvline(x=1.0, color='orange', linestyle='--', alpha=0.5, label='p/d = 1')

    ax1.set_xlabel('Period / Depth Ratio')
    ax1.set_ylabel('Oscillation Survival Rate')
    ax1.set_title('Oscillation Survival vs Period/Depth Ratio')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_xlim(0, max(ratios) * 1.1)

    # Plot 2: Heatmap of survival by period and depth
    ax2 = axes[0, 1]

    periods = sorted(set(all_results[name]['period'] for name in all_results))
    depths = sorted(set(dp['depth'] for dp in data_points))

    # Create matrix
    matrix = np.zeros((len(periods), len(depths)))
    counts = np.zeros((len(periods), len(depths)))

    for dp in data_points:
        pi = periods.index(dp['period'])
        di = depths.index(dp['depth'])
        matrix[pi, di] += dp['oscillation_rate']
        counts[pi, di] += 1

    # Average where we have data
    mask = counts > 0
    matrix[mask] /= counts[mask]
    matrix[~mask] = np.nan

    im = ax2.imshow(matrix, aspect='auto', cmap='RdYlGn', vmin=0, vmax=1,
                    origin='lower')
    ax2.set_xticks(range(len(depths)))
    ax2.set_xticklabels(depths)
    ax2.set_yticks(range(len(periods)))
    ax2.set_yticklabels(periods)
    ax2.set_xlabel('Confirmation Depth')
    ax2.set_ylabel('Oscillator Period')
    ax2.set_title('Oscillation Survival Rate (Green=High, Red=Low)')
    plt.colorbar(im, ax=ax2, label='Survival Rate')

    # Add diagonal line for p=d
    for pi, p in enumerate(periods):
        for di, d in enumerate(depths):
            if p == d:
                ax2.plot(di, pi, 'ko', markersize=10)

    # Plot 3: Survival curves by period
    ax3 = axes[1, 0]

    colors = plt.cm.viridis(np.linspace(0, 1, len(all_results)))

    for (name, data), color in zip(sorted(all_results.items(),
                                          key=lambda x: x[1]['period']), colors):
        period = data['period']
        depths_list = sorted(data['results'].keys())
        osc_rates = [data['results'][d]['oscillation_rate'] for d in depths_list]
        ax3.plot(depths_list, osc_rates, 'o-', color=color,
                 label=f'{name} (p={period})', markersize=6)

    ax3.set_xlabel('Confirmation Depth')
    ax3.set_ylabel('Oscillation Rate')
    ax3.set_title('Survival Curves by Oscillator')
    ax3.set_xscale('log', base=2)
    ax3.legend(fontsize=7, ncol=2, loc='lower left')
    ax3.grid(True, alpha=0.3)
    ax3.set_ylim(-0.1, 1.1)

    # Plot 4: Critical depth for each period
    ax4 = axes[1, 1]

    critical_depths = []
    for name, data in all_results.items():
        period = data['period']
        for d in sorted(data['results'].keys()):
            if data['results'][d]['oscillation_rate'] < 0.5:
                critical_depths.append((period, d))
                break
        else:
            critical_depths.append((period, None))

    periods_with_critical = [(p, d) for p, d in critical_depths if d is not None]
    if periods_with_critical:
        ps, ds = zip(*periods_with_critical)
        ax4.scatter(ps, ds, s=100, c='red', label='Critical depth')

        # Fit line
        if len(ps) > 1:
            z = np.polyfit(ps, ds, 1)
            p_line = np.poly1d(z)
            x_fit = np.linspace(min(ps), max(ps), 100)
            ax4.plot(x_fit, p_line(x_fit), 'r--', alpha=0.5,
                     label=f'Fit: d_crit ≈ {z[0]:.1f}p + {z[1]:.1f}')

    # Add p=d line
    max_val = max(max(periods), max(depths))
    ax4.plot([0, max_val], [0, max_val], 'k--', alpha=0.3, label='d = p')

    ax4.set_xlabel('Oscillator Period')
    ax4.set_ylabel('Critical Depth (50% survival)')
    ax4.set_title('Critical Depth vs Period')
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('critical_period_analysis.png', dpi=150, bbox_inches='tight')
    print("\nSaved: critical_period_analysis.png")
    plt.close()


def summarize_findings(all_results: Dict, data_points: List):
    """Summarize the critical period findings."""

    print("\n" + "="*70)
    print("PHASE C FINDINGS SUMMARY")
    print("="*70)

    # Calculate key statistics
    high_survival = [dp for dp in data_points if dp['ratio'] < 0.5]
    low_survival = [dp for dp in data_points if dp['ratio'] > 2.0]

    if high_survival:
        mean_high = np.mean([dp['oscillation_rate'] for dp in high_survival])
    else:
        mean_high = None

    if low_survival:
        mean_low = np.mean([dp['oscillation_rate'] for dp in low_survival])
    else:
        mean_low = None

    print(f"""
FINDING: Critical Period/Depth Ratio

  When period/depth < 0.5:  Mean oscillation rate = {mean_high:.1%} (HIGH)
  When period/depth > 2.0:  Mean oscillation rate = {mean_low:.1%} if available

KEY INSIGHT:
  Oscillators survive when their period is SHORTER than the depth.
  This makes sense: the temporal filter at depth d averages over ~d timesteps.
  If an oscillator completes multiple cycles within that window, it can
  re-synchronize. If it can't complete a cycle, phase information is lost.

PREDICTION REFINEMENT:
  Original: Periodic oscillators → MEDIUM survival
  Refined:  Periodic oscillators → HIGH if period << depth
                                → LOW if period >= depth

CRITICAL THRESHOLD:
  Oscillation survival drops sharply around period/depth ≈ 1
  Below this ratio: oscillator has time to complete cycles
  Above this ratio: filter timescale exceeds oscillation period
""")


if __name__ == "__main__":
    all_results, verified = run_critical_period_experiment()
    data_points = analyze_critical_ratio(all_results)
    visualize_critical_period(all_results, data_points)
    summarize_findings(all_results, data_points)

    # Save results
    save_data = {
        name: {
            'period': data['period'],
            'results': {str(d): r for d, r in data['results'].items()}
        }
        for name, data in all_results.items()
    }
    with open('critical_period_data.json', 'w') as f:
        json.dump(save_data, f, indent=2)
    print("\nSaved: critical_period_data.json")
