"""
Phase B: Dynamical Closure Hypothesis
======================================

Hypothesis: Temporally invariant structures are dynamically closed -
their evolution under the base rule maps back to themselves or
equivalent structures (up to translation).

Test Protocol:
1. Enumerate minimal structures per substrate
2. Classify by closure (period, translation, decay)
3. Predict survival based on closure type
4. Measure actual survival at depth {4, 8, 16}
5. Compare predictions to observations
"""

import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Set, Optional
import json

from temporal_invariants import (
    Substrate1D, SubstrateLife, StickyEngine,
    compression_ratio, rule_to_table
)


# =============================================================================
# DYNAMICAL CLOSURE DEFINITIONS
# =============================================================================

@dataclass
class StructureClassification:
    """Classification of a structure's dynamical properties."""
    name: str
    pattern: np.ndarray
    closure_type: str  # 'still', 'oscillator', 'glider', 'decaying', 'expanding'
    period: int  # For oscillators/gliders
    translation: int  # For gliders (cells moved per period)
    decay_time: Optional[int] = None  # For decaying structures
    predicted_survival: str = "unknown"  # 'high', 'medium', 'low'
    reasoning: str = ""


def evolve_pattern_1d(pattern: np.ndarray, rule_num: int, steps: int,
                      padding: int = 20) -> List[np.ndarray]:
    """Evolve a 1D pattern and return history."""
    width = len(pattern) + 2 * padding
    substrate = Substrate1D(rule_num, width)

    # Place pattern in center
    state = np.zeros(width, dtype=np.uint8)
    start = padding
    state[start:start+len(pattern)] = pattern
    substrate.set_state(state)

    history = [substrate.get_state().copy()]
    for _ in range(steps):
        substrate.step()
        history.append(substrate.get_state().copy())

    return history


def find_period_1d(history: List[np.ndarray], max_period: int = 50) -> Tuple[int, int]:
    """
    Find period and translation of a pattern from its evolution history.

    Returns: (period, translation) where translation is shift per period.
    Returns (0, 0) if pattern decays or expands indefinitely.
    """
    initial = history[0]

    for p in range(1, min(max_period, len(history))):
        current = history[p]

        # Check for exact match (still life or returned oscillator)
        if np.array_equal(initial, current):
            return (p, 0)

        # Check for translated match (glider)
        # Try shifts up to p cells
        for shift in range(-p, p+1):
            if shift == 0:
                continue
            shifted = np.roll(current, -shift)
            if np.array_equal(initial, shifted):
                return (p, shift)

    # Check if pattern is decaying (becoming simpler)
    initial_sum = np.sum(initial)
    final_sum = np.sum(history[-1])

    if final_sum < initial_sum * 0.5:
        return (-1, 0)  # Decaying
    elif final_sum > initial_sum * 1.5:
        return (-2, 0)  # Expanding

    return (0, 0)  # Unknown/complex


def classify_structure_1d(pattern: np.ndarray, rule_num: int,
                          name: str = "unnamed") -> StructureClassification:
    """Classify a 1D structure by its dynamical closure."""

    history = evolve_pattern_1d(pattern, rule_num, steps=100)
    period, translation = find_period_1d(history)

    if period > 0 and translation == 0:
        if period == 1:
            closure_type = "still"
            predicted = "high"
            reasoning = "Still life - maximally closed, should survive any depth"
        else:
            closure_type = "oscillator"
            predicted = "medium" if period <= 4 else "low"
            reasoning = f"Period-{period} oscillator - survival depends on period vs depth"
    elif period > 0 and translation != 0:
        closure_type = "glider"
        predicted = "high" if abs(translation) == 1 else "medium"
        reasoning = f"Glider (period={period}, speed={translation}) - robust if speed matches filter"
    elif period == -1:
        closure_type = "decaying"
        predicted = "low"
        reasoning = "Decays under deterministic rule - won't survive filtering"
    elif period == -2:
        closure_type = "expanding"
        predicted = "low"
        reasoning = "Expands indefinitely - not a bounded structure"
    else:
        closure_type = "complex"
        predicted = "unknown"
        reasoning = "Complex dynamics - need empirical test"

    return StructureClassification(
        name=name,
        pattern=pattern,
        closure_type=closure_type,
        period=max(0, period),
        translation=translation,
        predicted_survival=predicted,
        reasoning=reasoning
    )


# =============================================================================
# MINIMAL STRUCTURE ENUMERATION
# =============================================================================

def enumerate_1d_structures(max_size: int = 8) -> List[np.ndarray]:
    """
    Enumerate all possible 1D binary patterns up to given size.
    Returns canonical forms (no leading/trailing zeros, no duplicates up to reflection).
    """
    structures = []
    seen = set()

    for size in range(1, max_size + 1):
        for i in range(2**size):
            pattern = np.array([(i >> j) & 1 for j in range(size)], dtype=np.uint8)

            # Skip patterns with leading/trailing zeros
            if pattern[0] == 0 or pattern[-1] == 0:
                continue

            # Canonical form: prefer pattern over its reflection
            reflected = pattern[::-1]
            key = tuple(pattern)
            key_ref = tuple(reflected)

            canonical = min(key, key_ref)
            if canonical not in seen:
                seen.add(canonical)
                structures.append(np.array(canonical, dtype=np.uint8))

    return structures


def enumerate_life_structures() -> Dict[str, np.ndarray]:
    """Return known Life structures for testing."""
    structures = {}

    # Still lifes
    structures['block'] = np.array([[1,1],[1,1]], dtype=np.uint8)
    structures['beehive'] = np.array([[0,1,1,0],[1,0,0,1],[0,1,1,0]], dtype=np.uint8)
    structures['loaf'] = np.array([[0,1,1,0],[1,0,0,1],[0,1,0,1],[0,0,1,0]], dtype=np.uint8)
    structures['boat'] = np.array([[1,1,0],[1,0,1],[0,1,0]], dtype=np.uint8)
    structures['tub'] = np.array([[0,1,0],[1,0,1],[0,1,0]], dtype=np.uint8)

    # Oscillators
    structures['blinker'] = np.array([[1,1,1]], dtype=np.uint8)  # Period 2
    structures['toad'] = np.array([[0,1,1,1],[1,1,1,0]], dtype=np.uint8)  # Period 2
    structures['beacon'] = np.array([[1,1,0,0],[1,1,0,0],[0,0,1,1],[0,0,1,1]], dtype=np.uint8)  # Period 2
    structures['pulsar'] = np.array([  # Period 3
        [0,0,1,1,1,0,0,0,1,1,1,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,0],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [0,0,1,1,1,0,0,0,1,1,1,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,1,1,1,0,0,0,1,1,1,0,0],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,1,1,1,0,0,0,1,1,1,0,0]
    ], dtype=np.uint8)

    # Gliders
    structures['glider'] = np.array([[0,1,0],[0,0,1],[1,1,1]], dtype=np.uint8)  # Period 4
    structures['lwss'] = np.array([  # Lightweight spaceship, Period 4
        [0,1,0,0,1],
        [1,0,0,0,0],
        [1,0,0,0,1],
        [1,1,1,1,0]
    ], dtype=np.uint8)

    # Decaying
    structures['r_pentomino'] = np.array([[0,1,1],[1,1,0],[0,1,0]], dtype=np.uint8)  # Methuselah

    return structures


# =============================================================================
# SURVIVAL MEASUREMENT
# =============================================================================

def measure_survival_1d(pattern: np.ndarray, rule_num: int,
                        depths: List[int] = [1, 4, 8, 16],
                        timesteps: int = 200, padding: int = 30,
                        num_trials: int = 5) -> Dict[int, Dict]:
    """
    Measure survival of a pattern at different depths.

    Returns metrics about whether the structure persists.
    """
    results = {}
    width = len(pattern) + 2 * padding

    for depth in depths:
        trial_results = []

        for trial in range(num_trials):
            substrate = Substrate1D(rule_num, width)

            # Place pattern in center
            state = np.zeros(width, dtype=np.uint8)
            start = padding
            state[start:start+len(pattern)] = pattern
            substrate.set_state(state)

            initial_mass = np.sum(pattern)
            initial_compression = compression_ratio(state)

            if depth == 1:
                # Standard CA
                for _ in range(timesteps):
                    substrate.step()
                final_state = substrate.get_state()
            else:
                # Sticky dynamics
                engine = StickyEngine(substrate)
                engine.reset(seed=42 + trial + depth * 100)

                for _ in range(timesteps * depth):
                    engine.step()
                final_state = substrate.get_state()

            # Measure survival metrics
            final_mass = np.sum(final_state)
            final_compression = compression_ratio(final_state)

            # Check if pattern region still has activity
            region = final_state[start-5:start+len(pattern)+5]
            region_mass = np.sum(region)

            trial_results.append({
                'mass_ratio': final_mass / max(initial_mass, 1),
                'region_mass': region_mass,
                'compression': final_compression,
                'survived': region_mass > 0
            })

        # Aggregate across trials
        results[depth] = {
            'survival_rate': np.mean([t['survived'] for t in trial_results]),
            'mean_mass_ratio': np.mean([t['mass_ratio'] for t in trial_results]),
            'mean_compression': np.mean([t['compression'] for t in trial_results]),
            'std_mass_ratio': np.std([t['mass_ratio'] for t in trial_results])
        }

    return results


def measure_survival_life(pattern: np.ndarray, name: str,
                          depths: List[int] = [1, 4, 8, 16],
                          timesteps: int = 200, padding: int = 20,
                          num_trials: int = 5) -> Dict[int, Dict]:
    """Measure survival of a Life pattern at different depths."""
    results = {}

    h, w = pattern.shape
    grid_h = h + 2 * padding
    grid_w = w + 2 * padding

    for depth in depths:
        trial_results = []

        for trial in range(num_trials):
            substrate = SubstrateLife(grid_w, grid_h)

            # Place pattern in center
            state = np.zeros((grid_h, grid_w), dtype=np.uint8)
            y_start = padding
            x_start = padding
            state[y_start:y_start+h, x_start:x_start+w] = pattern
            substrate.set_state(state)

            initial_mass = np.sum(pattern)

            if depth == 1:
                for _ in range(timesteps):
                    substrate.step()
                final_state = substrate.get_state()
            else:
                engine = StickyEngine(substrate)
                engine.reset(seed=42 + trial + depth * 100)

                for _ in range(timesteps * depth):
                    engine.step()
                final_state = substrate.get_state()

            # Measure survival
            final_mass = np.sum(final_state)

            # Check region around original placement
            region = final_state[y_start-5:y_start+h+5, x_start-5:x_start+w+5]
            region_mass = np.sum(region)

            trial_results.append({
                'mass_ratio': final_mass / max(initial_mass, 1),
                'region_mass': region_mass,
                'survived': region_mass > 0
            })

        results[depth] = {
            'survival_rate': np.mean([t['survived'] for t in trial_results]),
            'mean_mass_ratio': np.mean([t['mass_ratio'] for t in trial_results]),
            'std_mass_ratio': np.std([t['mass_ratio'] for t in trial_results])
        }

    return results


# =============================================================================
# MAIN PHASE B EXPERIMENT
# =============================================================================

def run_phase_b():
    """Run the full Phase B hypothesis test."""

    print("="*70)
    print("PHASE B: Dynamical Closure Hypothesis Test")
    print("="*70)

    # =========================================================================
    # Part 1: 1D Rules - Classify minimal structures
    # =========================================================================

    rules_to_test = [110, 54, 30, 184]
    all_results = {}

    for rule_num in rules_to_test:
        print(f"\n{'='*70}")
        print(f"Rule {rule_num}: Classifying Structures")
        print("="*70)

        # Get small structures
        structures = enumerate_1d_structures(max_size=6)
        print(f"Testing {len(structures)} minimal structures...")

        classifications = []
        for i, pattern in enumerate(structures):
            name = f"pattern_{i}"
            cls = classify_structure_1d(pattern, rule_num, name)
            classifications.append(cls)

        # Summarize by closure type
        type_counts = defaultdict(int)
        for cls in classifications:
            type_counts[cls.closure_type] += 1

        print(f"\nClosure type distribution:")
        for ctype, count in sorted(type_counts.items()):
            print(f"  {ctype}: {count}")

        # Select representative structures for survival testing
        representatives = {}

        for cls in classifications:
            if cls.closure_type not in representatives:
                representatives[cls.closure_type] = cls
            elif len(cls.pattern) < len(representatives[cls.closure_type].pattern):
                representatives[cls.closure_type] = cls

        print(f"\nRepresentative structures selected:")
        for ctype, cls in sorted(representatives.items()):
            print(f"  {ctype}: {cls.pattern.tolist()} (period={cls.period})")

        # Measure survival
        print(f"\nMeasuring survival...")
        survival_results = {}

        for ctype, cls in representatives.items():
            survival = measure_survival_1d(cls.pattern, rule_num)
            survival_results[ctype] = {
                'classification': cls,
                'survival': survival
            }

            print(f"\n  {ctype} ({cls.pattern.tolist()}):")
            print(f"    Predicted: {cls.predicted_survival}")
            for d, stats in survival.items():
                print(f"    d={d}: survival={stats['survival_rate']:.2f}, "
                      f"mass_ratio={stats['mean_mass_ratio']:.2f}")

        all_results[f'rule_{rule_num}'] = {
            'classifications': [(c.name, c.closure_type, c.period, c.predicted_survival)
                               for c in classifications],
            'survival_results': {k: {
                'pattern': v['classification'].pattern.tolist(),
                'closure_type': v['classification'].closure_type,
                'predicted': v['classification'].predicted_survival,
                'survival': {str(d): s for d, s in v['survival'].items()}
            } for k, v in survival_results.items()}
        }

    # =========================================================================
    # Part 2: Life - Test known structures
    # =========================================================================

    print(f"\n{'='*70}")
    print("Game of Life: Testing Known Structures")
    print("="*70)

    life_structures = enumerate_life_structures()
    life_results = {}

    # Classify each structure
    life_classifications = {
        'block': ('still', 1, 'high', 'Still life - maximally stable'),
        'beehive': ('still', 1, 'high', 'Still life'),
        'loaf': ('still', 1, 'high', 'Still life'),
        'boat': ('still', 1, 'high', 'Still life'),
        'tub': ('still', 1, 'high', 'Still life'),
        'blinker': ('oscillator', 2, 'medium', 'Period-2 oscillator'),
        'toad': ('oscillator', 2, 'medium', 'Period-2 oscillator'),
        'beacon': ('oscillator', 2, 'medium', 'Period-2 oscillator'),
        'pulsar': ('oscillator', 3, 'medium', 'Period-3 oscillator'),
        'glider': ('glider', 4, 'high', 'Period-4 glider - robust'),
        'lwss': ('glider', 4, 'medium', 'Period-4 spaceship - larger'),
        'r_pentomino': ('methuselah', 0, 'low', 'Explodes then settles - not closed')
    }

    print("\nMeasuring survival of Life structures...")

    for name, pattern in life_structures.items():
        ctype, period, predicted, reasoning = life_classifications[name]
        print(f"\n{name} ({ctype}, period={period}):")
        print(f"  Predicted: {predicted} ({reasoning})")

        survival = measure_survival_life(pattern, name)

        for d, stats in survival.items():
            print(f"  d={d}: survival={stats['survival_rate']:.2f}, "
                  f"mass_ratio={stats['mean_mass_ratio']:.2f}")

        life_results[name] = {
            'closure_type': ctype,
            'period': period,
            'predicted': predicted,
            'survival': {str(d): s for d, s in survival.items()}
        }

    all_results['life'] = life_results

    # =========================================================================
    # Part 3: Hypothesis Evaluation
    # =========================================================================

    print(f"\n{'='*70}")
    print("HYPOTHESIS EVALUATION")
    print("="*70)

    # Count prediction accuracy
    correct = 0
    total = 0
    mismatches = []

    # For 1D rules
    for rule_key, data in all_results.items():
        if rule_key == 'life':
            continue

        if 'survival_results' in data:
            for ctype, res in data['survival_results'].items():
                predicted = res['predicted']
                survival_d16 = res['survival']['16']['survival_rate']

                # Map prediction to expected survival rate
                expected_high = survival_d16 >= 0.7
                expected_low = survival_d16 <= 0.3

                if predicted == 'high':
                    if expected_high:
                        correct += 1
                    else:
                        mismatches.append((rule_key, ctype, predicted, survival_d16))
                elif predicted == 'low':
                    if expected_low:
                        correct += 1
                    else:
                        mismatches.append((rule_key, ctype, predicted, survival_d16))
                else:
                    pass  # Skip 'medium' and 'unknown'
                total += 1 if predicted in ['high', 'low'] else 0

    # For Life
    for name, res in life_results.items():
        predicted = res['predicted']
        survival_d16 = res['survival']['16']['survival_rate']

        expected_high = survival_d16 >= 0.7
        expected_low = survival_d16 <= 0.3

        if predicted == 'high':
            if expected_high:
                correct += 1
            else:
                mismatches.append(('life', name, predicted, survival_d16))
        elif predicted == 'low':
            if expected_low:
                correct += 1
            else:
                mismatches.append(('life', name, predicted, survival_d16))
        total += 1 if predicted in ['high', 'low'] else 0

    accuracy = correct / total if total > 0 else 0

    print(f"\nPrediction accuracy: {correct}/{total} = {accuracy:.1%}")

    if mismatches:
        print(f"\nMismatches (predictions that failed):")
        for substrate, structure, predicted, actual in mismatches:
            print(f"  {substrate}/{structure}: predicted {predicted}, got {actual:.2f}")
    else:
        print("\nNo mismatches - hypothesis fully confirmed!")

    return all_results, accuracy, mismatches


def visualize_phase_b_results(all_results: Dict):
    """Create visualization of Phase B results."""

    # Create survival vs depth plots for each substrate
    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    axes = axes.flatten()

    # Plot 1D rules
    rule_indices = {'rule_110': 0, 'rule_54': 1, 'rule_30': 2, 'rule_184': 3}

    for rule_key, idx in rule_indices.items():
        if rule_key not in all_results:
            continue

        ax = axes[idx]
        data = all_results[rule_key]['survival_results']

        for ctype, res in data.items():
            depths = [1, 4, 8, 16]
            survivals = [res['survival'][str(d)]['survival_rate'] for d in depths]
            ax.plot(depths, survivals, 'o-', label=ctype, markersize=8)

        ax.set_xlabel('Confirmation Depth')
        ax.set_ylabel('Survival Rate')
        ax.set_title(f'{rule_key.replace("_", " ").title()}: Structure Survival')
        ax.set_xscale('log', base=2)
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)
        ax.set_ylim(-0.1, 1.1)

    # Plot Life
    ax = axes[4]
    life_data = all_results['life']

    closure_colors = {
        'still': 'green',
        'oscillator': 'blue',
        'glider': 'red',
        'methuselah': 'gray'
    }

    for name, res in life_data.items():
        ctype = res['closure_type']
        color = closure_colors.get(ctype, 'black')
        depths = [1, 4, 8, 16]
        survivals = [res['survival'][str(d)]['survival_rate'] for d in depths]
        ax.plot(depths, survivals, 'o-', label=name, color=color, markersize=6, alpha=0.7)

    ax.set_xlabel('Confirmation Depth')
    ax.set_ylabel('Survival Rate')
    ax.set_title('Game of Life: Structure Survival by Type')
    ax.set_xscale('log', base=2)
    ax.legend(fontsize=7, ncol=2)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(-0.1, 1.1)

    # Summary plot
    ax = axes[5]

    # Group by closure type across all substrates
    closure_survival = defaultdict(list)

    for rule_key, data in all_results.items():
        if rule_key == 'life':
            for name, res in data.items():
                ctype = res['closure_type']
                s16 = res['survival']['16']['survival_rate']
                closure_survival[ctype].append(s16)
        else:
            for ctype, res in data['survival_results'].items():
                s16 = res['survival']['16']['survival_rate']
                closure_survival[ctype].append(s16)

    types = list(closure_survival.keys())
    means = [np.mean(closure_survival[t]) for t in types]
    stds = [np.std(closure_survival[t]) for t in types]

    colors = ['green' if m > 0.7 else 'red' if m < 0.3 else 'orange' for m in means]
    ax.bar(types, means, yerr=stds, capsize=5, color=colors, alpha=0.7)
    ax.set_xlabel('Closure Type')
    ax.set_ylabel('Mean Survival Rate @ d=16')
    ax.set_title('Survival by Closure Type (All Substrates)')
    ax.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5)
    ax.set_ylim(0, 1.1)
    plt.xticks(rotation=45, ha='right')

    plt.tight_layout()
    plt.savefig('phase_b_results.png', dpi=150, bbox_inches='tight')
    print(f"\nSaved: phase_b_results.png")
    plt.close()


if __name__ == "__main__":
    results, accuracy, mismatches = run_phase_b()
    visualize_phase_b_results(results)

    # Save results
    with open('phase_b_data.json', 'w') as f:
        # Convert numpy arrays to lists for JSON serialization
        json_safe = {}
        for k, v in results.items():
            if k == 'life':
                json_safe[k] = v
            else:
                json_safe[k] = {
                    'classifications': v.get('classifications', []),
                    'survival_results': v.get('survival_results', {})
                }
        json.dump(json_safe, f, indent=2, default=str)
    print("Saved: phase_b_data.json")
