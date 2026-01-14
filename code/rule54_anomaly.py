"""
Rule 54 Anomaly Investigation
==============================
Rule 54 shows non-monotonic depth response. Why?
"""

import numpy as np
import matplotlib.pyplot as plt
from temporal_invariants import (
    Substrate1D, StickyEngine, compression_ratio, activity, density, local_entropy
)


def investigate_rule54():
    """Deep dive into Rule 54's anomalous behavior."""

    print("="*60)
    print("Rule 54 Anomaly Investigation")
    print("="*60)

    # Extended depth range to see full non-monotonic behavior
    depths = [1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 24, 32]
    width = 200
    steps = 500

    results = {
        'compression': [],
        'activity': [],
        'density': [],
        'depth_achieved': []
    }

    # Collect spacetime diagrams at key depths
    spacetime_samples = {}

    for depth in depths:
        print(f"\nDepth {depth}...")

        # Create fresh substrate
        substrate = Substrate1D(54, width)
        np.random.seed(42)
        substrate.reset(seed=42, pattern="random")

        if depth == 1:
            # Standard CA
            compressions = []
            activities = []
            densities = []
            spacetime = []

            prev_state = substrate.get_state()
            for t in range(steps):
                state = substrate.get_state()
                compressions.append(compression_ratio(state))
                activities.append(np.mean(state != prev_state))
                densities.append(np.mean(state))
                spacetime.append(state.copy())
                prev_state = state.copy()
                substrate.step()

            results['compression'].append(np.mean(compressions))
            results['activity'].append(np.mean(activities))
            results['density'].append(np.mean(densities))
            results['depth_achieved'].append(1.0)

            if depth in [1, 4, 8, 16]:
                spacetime_samples[depth] = np.array(spacetime[:200])

        else:
            # Sticky dynamics
            engine = StickyEngine(substrate)
            engine.reset(seed=42)

            effective_steps = depth * steps
            sample_interval = depth

            compressions = []
            activities = []
            densities = []
            depth_vals = []
            spacetime = []

            prev_state = substrate.get_state()
            for t in range(effective_steps):
                state, stats = engine.step()
                depth_vals.append(stats['mean_depth'])

                if t % sample_interval == 0:
                    compressions.append(compression_ratio(state))
                    activities.append(np.mean(state != prev_state))
                    densities.append(np.mean(state))
                    spacetime.append(state.copy())
                    prev_state = state.copy()

            results['compression'].append(np.mean(compressions))
            results['activity'].append(np.mean(activities))
            results['density'].append(np.mean(densities))
            results['depth_achieved'].append(np.mean([d for d in depth_vals if d > 0]))

            if depth in [1, 4, 8, 16]:
                spacetime_samples[depth] = np.array(spacetime[:200])

        print(f"  Compression: {results['compression'][-1]:.3f}")
        print(f"  Activity: {results['activity'][-1]:.4f}")
        print(f"  Density: {results['density'][-1]:.3f}")

    # Plot results
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    ax1 = axes[0, 0]
    ax1.plot(depths, results['compression'], 'o-', markersize=8)
    ax1.set_xlabel('Confirmation Depth')
    ax1.set_ylabel('Compression (bits/cell)')
    ax1.set_title('Rule 54: Compression vs Depth')
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=min(results['compression']), color='r', linestyle='--', alpha=0.5)

    ax2 = axes[0, 1]
    ax2.plot(depths, results['activity'], 'o-', color='red', markersize=8)
    ax2.set_xlabel('Confirmation Depth')
    ax2.set_ylabel('Activity')
    ax2.set_title('Rule 54: Activity vs Depth (NON-MONOTONIC)')
    ax2.grid(True, alpha=0.3)

    ax3 = axes[1, 0]
    ax3.plot(depths, results['density'], 'o-', color='green', markersize=8)
    ax3.set_xlabel('Confirmation Depth')
    ax3.set_ylabel('Density')
    ax3.set_title('Rule 54: Density vs Depth')
    ax3.grid(True, alpha=0.3)

    ax4 = axes[1, 1]
    ax4.plot(depths, results['depth_achieved'], 'o-', color='purple', markersize=8)
    ax4.set_xlabel('Target Depth')
    ax4.set_ylabel('Achieved Mean Depth')
    ax4.set_title('Rule 54: Depth Achieved vs Target')
    ax4.grid(True, alpha=0.3)
    ax4.plot(depths, depths, '--', color='gray', alpha=0.5, label='y=x')
    ax4.legend()

    plt.tight_layout()
    plt.savefig('rule54_anomaly.png', dpi=150, bbox_inches='tight')
    print(f"\nSaved: rule54_anomaly.png")
    plt.close()

    # Spacetime comparison
    if spacetime_samples:
        fig, axes = plt.subplots(len(spacetime_samples), 1,
                                figsize=(14, 3*len(spacetime_samples)))
        for i, (d, st) in enumerate(sorted(spacetime_samples.items())):
            ax = axes[i] if len(spacetime_samples) > 1 else axes
            ax.imshow(st, cmap='binary', aspect='auto', interpolation='nearest')
            ax.set_title(f'Rule 54 @ Depth {d}')
            ax.set_xlabel('Position')
            ax.set_ylabel('Time')

        plt.tight_layout()
        plt.savefig('rule54_spacetime.png', dpi=150, bbox_inches='tight')
        print(f"Saved: rule54_spacetime.png")
        plt.close()

    # Analyze the non-monotonicity
    print("\n" + "="*60)
    print("Non-Monotonicity Analysis")
    print("="*60)

    min_activity_depth = depths[np.argmin(results['activity'])]
    min_activity = min(results['activity'])

    print(f"\nActivity minimum at depth {min_activity_depth}: {min_activity:.4f}")
    print(f"Activity at depth 1: {results['activity'][0]:.4f}")
    print(f"Activity at depth 32: {results['activity'][-1]:.4f}")

    # Is there a recovery?
    if results['activity'][-1] > min_activity:
        recovery_ratio = results['activity'][-1] / min_activity
        print(f"\nRecovery ratio (d=32 / d={min_activity_depth}): {recovery_ratio:.2f}x")
        print("ANOMALY CONFIRMED: Activity recovers after minimum")
    else:
        print("\nNo clear recovery - may need higher depths")

    return results, depths


def analyze_rule54_mechanism():
    """
    Investigate WHY Rule 54 shows non-monotonic behavior.

    Hypothesis: Rule 54 has two competing dynamics:
    1. At low depth: High-frequency oscillations dominate
    2. At medium depth: Oscillations are filtered out -> low activity
    3. At high depth: New slower dynamics emerge -> activity increases
    """

    print("\n" + "="*60)
    print("Mechanism Investigation")
    print("="*60)

    # Look at the rule table
    from temporal_invariants import rule_to_table
    table = rule_to_table(54)

    print("\nRule 54 transition table:")
    for neighborhood, result in sorted(table.items()):
        print(f"  {neighborhood} -> {result}")

    # Count symmetries
    flips = sum(1 for n, r in table.items() if r != n[1])
    print(f"\nTransitions that flip center cell: {flips}/8")

    # Analyze period-2 stability
    # A cell oscillates if its neighborhood creates alternating outputs
    print("\nAnalyzing oscillation potential...")

    # For Rule 54: 0011 0110 -> 54 in binary
    # 54 = 00110110
    # Neighborhood 000->0, 001->1, 010->1, 011->0, 100->1, 101->1, 110->0, 111->0

    oscillators = []
    for left in [0, 1]:
        for center in [0, 1]:
            for right in [0, 1]:
                n1 = (left, center, right)
                r1 = table[n1]
                # What happens if center flips?
                n2 = (left, r1, right)
                r2 = table[n2]
                if r2 == center:  # Returns to original
                    oscillators.append((n1, r1, n2, r2))

    print(f"\nNeighborhoods supporting period-2 oscillation: {len(oscillators)}")
    for n1, r1, n2, r2 in oscillators:
        print(f"  {n1} -> {r1}, then {n2} -> {r2}")


if __name__ == "__main__":
    results, depths = investigate_rule54()
    analyze_rule54_mechanism()
