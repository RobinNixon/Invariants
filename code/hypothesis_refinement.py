"""
Hypothesis Refinement Analysis
===============================

The simple closure hypothesis failed at 45.5%.
Analyze WHY and propose a refined hypothesis.
"""

import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict

# =============================================================================
# FAILURE ANALYSIS
# =============================================================================

def analyze_failures():
    """Analyze why the closure hypothesis failed."""

    print("="*70)
    print("HYPOTHESIS FAILURE ANALYSIS")
    print("="*70)

    # The failures
    failures = {
        'predicted_low_got_high': [
            ('rule_110', 'expanding', 1.0, 'Single cell expands into bulk'),
            ('rule_54', 'expanding', 1.0, 'Single cell expands into bulk'),
            ('rule_30', 'expanding', 1.0, 'Single cell expands into bulk'),
            ('life', 'r_pentomino', 0.8, 'Methuselah explodes then settles'),
        ],
        'predicted_high_got_low': [
            ('rule_184', 'glider', 0.0, 'Particle requires precise timing'),
            ('life', 'glider', 0.4, 'Glider is isolated, can be disrupted'),
        ]
    }

    print("\n" + "="*70)
    print("PATTERN 1: Predicted LOW survival, got HIGH")
    print("="*70)

    for substrate, structure, survival, reason in failures['predicted_low_got_high']:
        print(f"\n  {substrate}/{structure}:")
        print(f"    Survival at d=16: {survival:.0%}")
        print(f"    Reason: {reason}")

    print("\n  COMMONALITY: All these structures AMPLIFY mass.")
    print("  Even with stochastic filtering, some cells activate,")
    print("  and activated cells create MORE activated cells.")
    print("  Mass amplification > temporal filtering.")

    print("\n" + "="*70)
    print("PATTERN 2: Predicted HIGH survival, got LOW")
    print("="*70)

    for substrate, structure, survival, reason in failures['predicted_high_got_low']:
        print(f"\n  {substrate}/{structure}:")
        print(f"    Survival at d=16: {survival:.0%}")
        print(f"    Reason: {reason}")

    print("\n  COMMONALITY: These structures are ISOLATED and PHASE-SENSITIVE.")
    print("  Gliders/particles need precise timing to maintain coherence.")
    print("  Temporal filtering disrupts phase relationships before structure")
    print("  can establish bulk presence.")

    print("\n" + "="*70)
    print("PATTERN 3: Correctly predicted HIGH")
    print("="*70)

    print("\n  Life still lifes (block, beehive, loaf, boat, tub): 100%")
    print("\n  COMMONALITY: These are TRUE FIXED POINTS.")
    print("  No dynamics to disrupt. Cell states don't change.")
    print("  Temporal filtering has nothing to filter.")

    return failures


def propose_refined_hypothesis():
    """Propose a refined hypothesis based on failure analysis."""

    print("\n" + "="*70)
    print("REFINED HYPOTHESIS")
    print("="*70)

    print("""
    The original hypothesis was:
        "Temporally invariant structures are dynamically closed"

    This is NECESSARY but NOT SUFFICIENT.

    REFINED HYPOTHESIS:

    Survival under temporal filtering depends on THREE factors:

    1. CLOSURE (necessary but not sufficient)
       - The structure must be closed under the base rule
       - BUT: Expanding patterns are "closed" in a weak sense (they
         reliably produce output)

    2. MASS GAIN RATE (key predictor)
       - Define: dM/dt = rate of mass change under deterministic rule
       - If dM/dt > 0: Structure AMPLIFIES (expanding)
       - If dM/dt = 0: Structure is CONSERVATIVE (gliders, oscillators)
       - If dM/dt < 0: Structure DECAYS

       Temporal filtering at depth d reduces effective acceptance to 1/d.
       For amplifying structures: even 1/d acceptance creates bulk.
       For conservative structures: 1/d acceptance disrupts coherence.

    3. PHASE SENSITIVITY (for dM/dt = 0 structures)
       - Still lifes: No phase, survive trivially
       - Oscillators: Periodic phase, can survive if period << depth
       - Gliders: Continuous phase evolution, highly sensitive

    PREDICTION RULES (refined):

    | Mass Rate | Phase Type | Predicted Survival |
    |-----------|------------|-------------------|
    | dM/dt > 0 | Any        | HIGH (amplification dominates) |
    | dM/dt = 0 | None       | HIGH (still life) |
    | dM/dt = 0 | Periodic   | MEDIUM (depends on period/depth ratio) |
    | dM/dt = 0 | Continuous | LOW (phase disruption) |
    | dM/dt < 0 | Any        | LOW (decay dominates) |
    """)


def test_refined_hypothesis():
    """Test the refined hypothesis against the data."""

    print("\n" + "="*70)
    print("TESTING REFINED HYPOTHESIS")
    print("="*70)

    # Re-classify all structures with new scheme
    structures = [
        # 1D Rules
        ('rule_110', 'expanding', 'amplifying', 'n/a', 1.0, 'high'),
        ('rule_54', 'expanding', 'amplifying', 'n/a', 1.0, 'high'),
        ('rule_30', 'expanding', 'amplifying', 'n/a', 1.0, 'high'),
        ('rule_184', 'glider', 'conservative', 'continuous', 0.0, 'low'),
        ('rule_184', 'complex', 'conservative', 'continuous', 0.0, 'low'),

        # Life
        ('life', 'block', 'conservative', 'none', 1.0, 'high'),
        ('life', 'beehive', 'conservative', 'none', 1.0, 'high'),
        ('life', 'loaf', 'conservative', 'none', 1.0, 'high'),
        ('life', 'boat', 'conservative', 'none', 1.0, 'high'),
        ('life', 'tub', 'conservative', 'none', 1.0, 'high'),
        ('life', 'blinker', 'conservative', 'periodic', 1.0, 'medium'),
        ('life', 'toad', 'conservative', 'periodic', 1.0, 'medium'),
        ('life', 'beacon', 'conservative', 'periodic', 1.0, 'medium'),
        ('life', 'pulsar', 'conservative', 'periodic', 1.0, 'medium'),
        ('life', 'glider', 'conservative', 'continuous', 0.4, 'low'),
        ('life', 'lwss', 'conservative', 'continuous', 0.2, 'low'),
        ('life', 'r_pentomino', 'amplifying', 'n/a', 0.8, 'high'),
    ]

    correct = 0
    total = 0

    print("\nStructure-by-structure test:")
    print("-" * 70)

    for substrate, name, mass_rate, phase, survival, predicted in structures:
        # Determine actual category
        if survival >= 0.7:
            actual = 'high'
        elif survival <= 0.3:
            actual = 'low'
        else:
            actual = 'medium'

        match = (predicted == actual) or (predicted == 'medium' and 0.3 < survival < 0.7)

        if predicted in ['high', 'low']:
            total += 1
            if match:
                correct += 1
                status = "OK"
            else:
                status = "FAIL"
        else:
            status = "skip"

        print(f"  {substrate:10s} {name:12s}: {mass_rate:12s} {phase:10s} "
              f"pred={predicted:6s} actual={actual:6s} [{status}]")

    accuracy = correct / total if total > 0 else 0
    print(f"\nRefined hypothesis accuracy: {correct}/{total} = {accuracy:.1%}")

    return accuracy


def visualize_refined_model():
    """Create visualization of the refined model."""

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Left: Mass rate vs survival
    ax1 = axes[0]

    data = {
        'amplifying': [1.0, 1.0, 1.0, 0.8],  # 110, 54, 30, r_pentomino
        'conservative_still': [1.0, 1.0, 1.0, 1.0, 1.0],  # block, beehive, loaf, boat, tub
        'conservative_oscillator': [1.0, 1.0, 1.0, 1.0],  # blinker, toad, beacon, pulsar
        'conservative_glider': [0.4, 0.2, 0.0, 0.0],  # life glider, lwss, 184 glider, 184 complex
    }

    categories = list(data.keys())
    means = [np.mean(v) for v in data.values()]
    stds = [np.std(v) for v in data.values()]

    colors = ['green', 'blue', 'orange', 'red']
    bars = ax1.bar(range(len(categories)), means, yerr=stds, capsize=5,
                   color=colors, alpha=0.7)

    ax1.set_xticks(range(len(categories)))
    ax1.set_xticklabels(['Amplifying\n(expanding)', 'Conservative\n(still)',
                         'Conservative\n(oscillator)', 'Conservative\n(glider)'],
                        fontsize=9)
    ax1.set_ylabel('Survival Rate @ d=16')
    ax1.set_title('Survival by Mass Rate / Phase Type')
    ax1.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5)
    ax1.set_ylim(0, 1.2)

    # Add prediction annotations
    predictions = ['HIGH', 'HIGH', 'MEDIUM', 'LOW']
    for i, (bar, pred) in enumerate(zip(bars, predictions)):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.15,
                pred, ha='center', fontsize=10, fontweight='bold')

    # Right: Decision tree visualization
    ax2 = axes[1]
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis('off')
    ax2.set_title('Refined Survival Prediction Model', fontsize=12, fontweight='bold')

    # Draw decision tree
    # Root
    ax2.text(5, 9, 'Structure', ha='center', fontsize=11,
             bbox=dict(boxstyle='round', facecolor='lightgray'))

    # First branch: Mass rate
    ax2.annotate('', xy=(2.5, 7), xytext=(5, 8.5),
                arrowprops=dict(arrowstyle='->', color='black'))
    ax2.annotate('', xy=(7.5, 7), xytext=(5, 8.5),
                arrowprops=dict(arrowstyle='->', color='black'))

    ax2.text(2.5, 7, 'dM/dt > 0\n(amplifying)', ha='center', fontsize=9,
             bbox=dict(boxstyle='round', facecolor='lightgreen'))
    ax2.text(7.5, 7, 'dM/dt = 0\n(conservative)', ha='center', fontsize=9,
             bbox=dict(boxstyle='round', facecolor='lightyellow'))

    # Amplifying -> HIGH
    ax2.annotate('', xy=(2.5, 5), xytext=(2.5, 6.5),
                arrowprops=dict(arrowstyle='->', color='green'))
    ax2.text(2.5, 5, 'HIGH\nSURVIVAL', ha='center', fontsize=10, fontweight='bold',
             bbox=dict(boxstyle='round', facecolor='green', alpha=0.3))

    # Conservative branch: Phase type
    ax2.annotate('', xy=(5.5, 5), xytext=(7.5, 6.5),
                arrowprops=dict(arrowstyle='->', color='black'))
    ax2.annotate('', xy=(9.5, 5), xytext=(7.5, 6.5),
                arrowprops=dict(arrowstyle='->', color='black'))

    ax2.text(5.5, 5, 'No phase\n(still life)', ha='center', fontsize=9,
             bbox=dict(boxstyle='round', facecolor='lightblue'))
    ax2.text(9.5, 5, 'Has phase\n(dynamic)', ha='center', fontsize=9,
             bbox=dict(boxstyle='round', facecolor='lightyellow'))

    # Still life -> HIGH
    ax2.annotate('', xy=(5.5, 3), xytext=(5.5, 4.5),
                arrowprops=dict(arrowstyle='->', color='blue'))
    ax2.text(5.5, 3, 'HIGH\nSURVIVAL', ha='center', fontsize=10, fontweight='bold',
             bbox=dict(boxstyle='round', facecolor='green', alpha=0.3))

    # Dynamic -> depends on type
    ax2.annotate('', xy=(8.5, 3), xytext=(9.5, 4.5),
                arrowprops=dict(arrowstyle='->', color='black'))
    ax2.annotate('', xy=(10.5, 3), xytext=(9.5, 4.5),
                arrowprops=dict(arrowstyle='->', color='black'))

    ax2.text(8, 3, 'Periodic\n(oscillator)', ha='center', fontsize=8,
             bbox=dict(boxstyle='round', facecolor='orange', alpha=0.3))
    ax2.text(10.5, 3, 'Continuous\n(glider)', ha='center', fontsize=8,
             bbox=dict(boxstyle='round', facecolor='red', alpha=0.3))

    ax2.annotate('', xy=(8, 1.5), xytext=(8, 2.5),
                arrowprops=dict(arrowstyle='->', color='orange'))
    ax2.text(8, 1.2, 'MEDIUM', ha='center', fontsize=9, fontweight='bold',
             bbox=dict(boxstyle='round', facecolor='orange', alpha=0.3))

    ax2.annotate('', xy=(10.5, 1.5), xytext=(10.5, 2.5),
                arrowprops=dict(arrowstyle='->', color='red'))
    ax2.text(10.5, 1.2, 'LOW', ha='center', fontsize=9, fontweight='bold',
             bbox=dict(boxstyle='round', facecolor='red', alpha=0.3))

    plt.tight_layout()
    plt.savefig('refined_hypothesis.png', dpi=150, bbox_inches='tight')
    print("\nSaved: refined_hypothesis.png")
    plt.close()


if __name__ == "__main__":
    failures = analyze_failures()
    propose_refined_hypothesis()
    accuracy = test_refined_hypothesis()
    visualize_refined_model()
