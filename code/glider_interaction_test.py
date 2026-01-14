"""
Glider Interaction Test for Rule 110
=====================================
Do glider collisions still produce structured output at depth 4? Depth 8?
"""

import numpy as np
import matplotlib.pyplot as plt
from temporal_invariants import (
    Substrate1D, StickyEngine, compression_ratio, activity, density
)

# =============================================================================
# RULE 110 GLIDER SETUP
# =============================================================================

def setup_glider_collision(width=300, separation=100):
    """
    Set up two colliding structures in Rule 110.

    Rule 110 has several known gliders. We'll create a configuration
    that produces propagating structures from specific initial conditions.
    """
    substrate = Substrate1D(110, width)

    # Initialize with specific pattern that generates gliders
    # Rule 110 from a single cell produces a complex pattern
    # We'll use two initial points that will eventually interact
    state = np.zeros(width, dtype=np.uint8)

    # Left glider source
    state[50] = 1

    # Right glider source (offset to create collision)
    state[250] = 1

    substrate.set_state(state)
    return substrate


def run_spacetime(substrate, steps=200, sticky_depth=None, seed=42):
    """
    Run CA and collect spacetime diagram.

    If sticky_depth is None, run standard CA.
    Otherwise, run with sticky dynamics at that depth.
    """
    spacetime = []
    width = substrate.width

    if sticky_depth is None or sticky_depth == 1:
        # Standard CA
        for t in range(steps):
            spacetime.append(substrate.get_state().copy())
            substrate.step()
    else:
        # Sticky dynamics
        engine = StickyEngine(substrate)
        engine.reset(seed=seed)

        # Run for depth * steps to get equivalent evolution
        effective_steps = sticky_depth * steps
        sample_interval = sticky_depth

        for t in range(effective_steps):
            if t % sample_interval == 0:
                spacetime.append(substrate.get_state().copy())
            engine.step()

    return np.array(spacetime)


def analyze_collision_region(spacetime, collision_time, collision_pos, window=30):
    """
    Analyze the structure of the collision region.

    Returns compression and local structure metrics.
    """
    t_start = max(0, collision_time - window)
    t_end = min(len(spacetime), collision_time + window)
    x_start = max(0, collision_pos - window)
    x_end = min(spacetime.shape[1], collision_pos + window)

    region = spacetime[t_start:t_end, x_start:x_end]

    return {
        'compression': compression_ratio(region),
        'density': np.mean(region),
        'activity': np.mean(np.diff(region, axis=0) != 0) if len(region) > 1 else 0,
        'size': region.shape
    }


def run_glider_test():
    """Run the full glider interaction test."""

    print("="*60)
    print("Rule 110 Glider Interaction Test")
    print("="*60)

    depths = [1, 2, 4, 8, 16]
    results = {}

    # Use consistent seed for reproducibility
    base_seed = 42
    steps = 300
    width = 300

    fig, axes = plt.subplots(len(depths), 1, figsize=(14, 3*len(depths)))

    for i, depth in enumerate(depths):
        print(f"\nRunning depth={depth}...")

        # Create fresh substrate
        substrate = setup_glider_collision(width=width)

        # Run and collect spacetime
        spacetime = run_spacetime(substrate, steps=steps, sticky_depth=depth, seed=base_seed)

        # Analyze compression over time
        compressions = [compression_ratio(spacetime[t]) for t in range(len(spacetime))]
        activities = []
        for t in range(1, len(spacetime)):
            activities.append(np.mean(spacetime[t] != spacetime[t-1]))

        # Find collision region (where activity is highest in middle of pattern)
        mid_region_activity = []
        for t in range(len(spacetime)):
            mid_slice = spacetime[t, width//3:2*width//3]
            mid_region_activity.append(np.mean(mid_slice))

        collision_time = np.argmax(mid_region_activity) if mid_region_activity else 0

        results[depth] = {
            'spacetime_shape': spacetime.shape,
            'mean_compression': np.mean(compressions),
            'final_compression': compressions[-1] if compressions else 0,
            'mean_activity': np.mean(activities) if activities else 0,
            'collision_time': collision_time,
            'mid_region_activity': mid_region_activity,
            'compressions': compressions
        }

        print(f"  Spacetime shape: {spacetime.shape}")
        print(f"  Mean compression: {results[depth]['mean_compression']:.3f}")
        print(f"  Final compression: {results[depth]['final_compression']:.3f}")
        print(f"  Mean activity: {results[depth]['mean_activity']:.4f}")

        # Plot spacetime diagram
        ax = axes[i]
        ax.imshow(spacetime, cmap='binary', aspect='auto', interpolation='nearest')
        ax.set_title(f'Rule 110 Spacetime @ Depth {depth}')
        ax.set_xlabel('Position')
        ax.set_ylabel('Time')

    plt.tight_layout()
    plt.savefig('glider_spacetime.png', dpi=150, bbox_inches='tight')
    print(f"\nSaved: glider_spacetime.png")
    plt.close()

    # Summary plot: compression vs depth
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    ax1 = axes[0]
    depth_list = list(results.keys())
    mean_comps = [results[d]['mean_compression'] for d in depth_list]
    final_comps = [results[d]['final_compression'] for d in depth_list]

    ax1.plot(depth_list, mean_comps, 'o-', label='Mean compression', markersize=10)
    ax1.plot(depth_list, final_comps, 's--', label='Final compression', markersize=8)
    ax1.set_xlabel('Confirmation Depth')
    ax1.set_ylabel('Compression (bits/cell)')
    ax1.set_xscale('log', base=2)
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_title('Glider Collision: Compression vs Depth')

    ax2 = axes[1]
    mean_acts = [results[d]['mean_activity'] for d in depth_list]
    ax2.plot(depth_list, mean_acts, 'o-', color='red', markersize=10)
    ax2.set_xlabel('Confirmation Depth')
    ax2.set_ylabel('Mean Activity')
    ax2.set_xscale('log', base=2)
    ax2.grid(True, alpha=0.3)
    ax2.set_title('Glider Collision: Activity vs Depth')

    plt.tight_layout()
    plt.savefig('glider_collision_summary.png', dpi=150, bbox_inches='tight')
    print(f"Saved: glider_collision_summary.png")
    plt.close()

    return results


def analyze_post_collision_structure(results):
    """Analyze whether collisions produce structured output."""

    print("\n" + "="*60)
    print("Post-Collision Structure Analysis")
    print("="*60)

    print("\nKey question: Do collisions produce structure or noise at high depth?")
    print("\nCompression trends (lower = more structured):")

    for d in sorted(results.keys()):
        comp = results[d]['mean_compression']
        act = results[d]['mean_activity']

        if comp < 1.0:
            verdict = "HIGHLY STRUCTURED"
        elif comp < 1.5:
            verdict = "STRUCTURED"
        elif comp < 2.0:
            verdict = "MODERATE STRUCTURE"
        else:
            verdict = "LOW STRUCTURE / NOISY"

        print(f"  Depth {d:2d}: {comp:.3f} bits/cell ({verdict}), activity={act:.4f}")

    # Compare to baseline noise
    noise_compression = compression_ratio(np.random.randint(0, 2, 300, dtype=np.uint8))
    print(f"\n  Random baseline: {noise_compression:.3f} bits/cell")


if __name__ == "__main__":
    results = run_glider_test()
    analyze_post_collision_structure(results)
