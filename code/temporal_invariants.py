"""
Temporal Invariants Investigation
=================================
Framework for probing which structures are invariant under temporal confirmation filtering.

Core Question: What survives as confirmation depth increases, and why?
"""

import numpy as np
import json
import zlib
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Callable
import random

# =============================================================================
# SUBSTRATE DEFINITIONS
# =============================================================================

def rule_to_table(rule_num: int) -> Dict[Tuple[int,int,int], int]:
    """Convert Wolfram rule number to lookup table."""
    table = {}
    for i in range(8):
        neighborhood = ((i >> 2) & 1, (i >> 1) & 1, i & 1)
        table[neighborhood] = (rule_num >> i) & 1
    return table

class Substrate1D:
    """1D elementary cellular automaton substrate."""

    def __init__(self, rule_num: int, width: int = 200):
        self.rule_num = rule_num
        self.width = width
        self.table = rule_to_table(rule_num)
        self.state = np.zeros(width, dtype=np.uint8)

    def reset(self, seed: Optional[int] = None, pattern: str = "random"):
        """Initialize state."""
        if seed is not None:
            np.random.seed(seed)

        if pattern == "random":
            self.state = np.random.randint(0, 2, self.width, dtype=np.uint8)
        elif pattern == "single":
            self.state = np.zeros(self.width, dtype=np.uint8)
            self.state[self.width // 2] = 1
        elif pattern == "block":
            self.state = np.zeros(self.width, dtype=np.uint8)
            mid = self.width // 2
            self.state[mid-5:mid+5] = 1
        else:
            self.state = np.zeros(self.width, dtype=np.uint8)

    def compute_next(self) -> np.ndarray:
        """Compute what the next state WOULD be (deterministic)."""
        next_state = np.zeros_like(self.state)
        for i in range(self.width):
            left = self.state[(i - 1) % self.width]
            center = self.state[i]
            right = self.state[(i + 1) % self.width]
            next_state[i] = self.table[(left, center, right)]
        return next_state

    def step(self):
        """Apply one deterministic step."""
        self.state = self.compute_next()

    def get_state(self) -> np.ndarray:
        return self.state.copy()

    def set_state(self, state: np.ndarray):
        self.state = state.copy()


class SubstrateLife:
    """2D Game of Life substrate."""

    def __init__(self, width: int = 100, height: int = 100):
        self.width = width
        self.height = height
        self.state = np.zeros((height, width), dtype=np.uint8)

    def reset(self, seed: Optional[int] = None, pattern: str = "random", density: float = 0.3):
        """Initialize state."""
        if seed is not None:
            np.random.seed(seed)

        if pattern == "random":
            self.state = (np.random.random((self.height, self.width)) < density).astype(np.uint8)
        elif pattern == "glider":
            self.state = np.zeros((self.height, self.width), dtype=np.uint8)
            # Place a glider
            self.state[1, 2] = 1
            self.state[2, 3] = 1
            self.state[3, 1:4] = 1
        elif pattern == "r_pentomino":
            self.state = np.zeros((self.height, self.width), dtype=np.uint8)
            mid_y, mid_x = self.height // 2, self.width // 2
            # R-pentomino
            self.state[mid_y, mid_x:mid_x+2] = 1
            self.state[mid_y+1, mid_x-1:mid_x+1] = 1
            self.state[mid_y+2, mid_x] = 1
        else:
            self.state = np.zeros((self.height, self.width), dtype=np.uint8)

    def count_neighbors(self) -> np.ndarray:
        """Count live neighbors for each cell."""
        neighbors = np.zeros_like(self.state, dtype=np.int32)
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dy == 0 and dx == 0:
                    continue
                neighbors += np.roll(np.roll(self.state, dy, axis=0), dx, axis=1)
        return neighbors

    def compute_next(self) -> np.ndarray:
        """Compute what the next state WOULD be."""
        neighbors = self.count_neighbors()
        # Birth: dead cell with exactly 3 neighbors becomes alive
        birth = (self.state == 0) & (neighbors == 3)
        # Survival: live cell with 2 or 3 neighbors survives
        survive = (self.state == 1) & ((neighbors == 2) | (neighbors == 3))
        return (birth | survive).astype(np.uint8)

    def step(self):
        """Apply one deterministic step."""
        self.state = self.compute_next()

    def get_state(self) -> np.ndarray:
        return self.state.copy()

    def set_state(self, state: np.ndarray):
        self.state = state.copy()


# =============================================================================
# STICKY DYNAMICS ENGINE
# =============================================================================

class StickyEngine:
    """
    Implements temporal confirmation filtering via sticky dynamics.

    Each cell tracks 'confirmation depth' - how many consecutive times
    the proposed update has been the same. Updates only accepted with
    probability ~1/depth, implementing a temporal low-pass filter.
    """

    def __init__(self, substrate, attempt_rate: float = 1.0):
        self.substrate = substrate
        self.attempt_rate = attempt_rate

        # Get state shape
        state = substrate.get_state()
        self.shape = state.shape

        # Track pending updates and their confirmation counts
        self.pending = np.zeros(self.shape, dtype=np.uint8)
        self.depth = np.ones(self.shape, dtype=np.int32)  # Start at 1

        # For reproducibility
        self.rng = np.random.default_rng()

    def reset(self, seed: Optional[int] = None):
        """Reset confirmation tracking."""
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        state = self.substrate.get_state()
        self.pending = np.zeros(self.shape, dtype=np.uint8)
        self.depth = np.ones(self.shape, dtype=np.int32)

    def step(self) -> Tuple[np.ndarray, Dict]:
        """
        Execute one sticky timestep.

        Returns: (new_state, stats_dict)
        """
        current = self.substrate.get_state()
        proposed = self.substrate.compute_next()

        # Which cells want to change?
        wants_change = proposed != current

        # Update confirmation depths
        # If proposed matches pending, increment depth
        # If proposed differs from pending, reset to 1
        same_as_pending = proposed == self.pending
        self.depth = np.where(same_as_pending & wants_change,
                              self.depth + 1,
                              np.ones(self.shape, dtype=np.int32))
        self.pending = proposed

        # Acceptance probability = 1/depth
        accept_prob = 1.0 / self.depth

        # Generate random values for acceptance
        rand = self.rng.random(self.shape)

        # Accept where: wants to change AND random < 1/depth
        accept = wants_change & (rand < accept_prob)

        # Apply accepted changes
        new_state = np.where(accept, proposed, current)
        self.substrate.set_state(new_state)

        # Statistics
        stats = {
            'attempted': np.sum(wants_change),
            'accepted': np.sum(accept),
            'mean_depth': np.mean(self.depth[wants_change]) if np.any(wants_change) else 0,
            'max_depth': np.max(self.depth)
        }

        return new_state, stats


# =============================================================================
# MEASUREMENT FUNCTIONS
# =============================================================================

def compression_ratio(state: np.ndarray) -> float:
    """
    Measure bits per cell via zlib compression.
    Lower = more compressible = more structure.
    """
    data = state.tobytes()
    if len(data) == 0:
        return 0.0
    compressed = zlib.compress(data, level=9)
    return len(compressed) * 8 / state.size

def activity(state1: np.ndarray, state2: np.ndarray) -> float:
    """Fraction of cells that changed between states."""
    if state1.size == 0:
        return 0.0
    return np.mean(state1 != state2)

def density(state: np.ndarray) -> float:
    """Fraction of cells that are 'on'."""
    return np.mean(state)

def local_entropy(state: np.ndarray, window: int = 5) -> np.ndarray:
    """
    Compute local entropy in sliding windows.
    For structure detection - low entropy regions may be coherent structures.
    """
    if state.ndim == 1:
        entropy_map = np.zeros_like(state, dtype=np.float32)
        for i in range(len(state)):
            start = max(0, i - window)
            end = min(len(state), i + window + 1)
            local = state[start:end]
            p = np.mean(local)
            if p == 0 or p == 1:
                entropy_map[i] = 0
            else:
                entropy_map[i] = -p * np.log2(p) - (1-p) * np.log2(1-p)
        return entropy_map
    else:
        # 2D case
        from scipy.ndimage import uniform_filter
        p = uniform_filter(state.astype(float), size=window, mode='wrap')
        entropy_map = np.zeros_like(p)
        valid = (p > 0) & (p < 1)
        entropy_map[valid] = -p[valid] * np.log2(p[valid]) - (1-p[valid]) * np.log2(1-p[valid])
        return entropy_map


# =============================================================================
# STRUCTURE DETECTION
# =============================================================================

# Known glider patterns for Rule 110
RULE_110_GLIDERS = {
    'A': np.array([1,1,1,0,0,0,1]),  # Period-4 glider (simplified)
    'B': np.array([1,1,0,1,1,1,0]),  # Another common structure
}

def find_template_matches(state: np.ndarray, template: np.ndarray) -> List[int]:
    """Find all positions where template matches in 1D state."""
    matches = []
    for i in range(len(state) - len(template) + 1):
        if np.array_equal(state[i:i+len(template)], template):
            matches.append(i)
    return matches

def count_structures_compression(state: np.ndarray, threshold: float = 0.5) -> int:
    """
    Count structures via compression-based detection.
    Regions with entropy significantly below average are counted as structures.
    """
    entropy_map = local_entropy(state)
    mean_entropy = np.mean(entropy_map)
    if mean_entropy == 0:
        return 0

    # Find low-entropy regions
    low_entropy = entropy_map < (threshold * mean_entropy)

    # Count connected components
    if state.ndim == 1:
        # Simple run counting for 1D
        changes = np.diff(low_entropy.astype(int))
        starts = np.sum(changes == 1)
        return max(starts, 1 if np.any(low_entropy) else 0)
    else:
        from scipy.ndimage import label
        labeled, count = label(low_entropy)
        return count


# =============================================================================
# EXPERIMENT RUNNER
# =============================================================================

@dataclass
class ExperimentConfig:
    """Configuration for a single experiment run."""
    substrate_type: str  # 'rule_110', 'rule_54', 'rule_30', 'rule_184', 'life'
    rule_num: Optional[int] = None  # For 1D CAs
    width: int = 200
    height: int = 100  # For 2D
    depth_values: List[int] = field(default_factory=lambda: [1, 2, 4, 8, 16])
    timesteps: int = 500
    seed: int = 42
    pattern: str = "random"

@dataclass
class ExperimentResult:
    """Results from a single experiment run."""
    config: ExperimentConfig
    compression_vs_time: Dict[int, List[float]] = field(default_factory=dict)
    activity_vs_time: Dict[int, List[float]] = field(default_factory=dict)
    density_vs_time: Dict[int, List[float]] = field(default_factory=dict)
    structure_count_vs_time: Dict[int, List[int]] = field(default_factory=dict)
    depth_stats: Dict[int, Dict] = field(default_factory=dict)


def create_substrate(config: ExperimentConfig):
    """Factory for creating substrates."""
    if config.substrate_type == 'life':
        sub = SubstrateLife(config.width, config.height)
        sub.reset(seed=config.seed, pattern=config.pattern)
        return sub
    else:
        rule_num = config.rule_num
        if rule_num is None:
            rule_num = int(config.substrate_type.split('_')[1])
        sub = Substrate1D(rule_num, config.width)
        sub.reset(seed=config.seed, pattern=config.pattern)
        return sub


def run_experiment(config: ExperimentConfig, verbose: bool = False) -> ExperimentResult:
    """
    Run a complete experiment across all specified depths.
    """
    result = ExperimentResult(config=config)

    for depth_target in config.depth_values:
        if verbose:
            print(f"  Running depth={depth_target}...")

        # Create fresh substrate
        substrate = create_substrate(config)

        # For depth=1, run standard CA (no stickiness)
        if depth_target == 1:
            compression_series = []
            activity_series = []
            density_series = []
            structure_series = []

            prev_state = substrate.get_state()
            for t in range(config.timesteps):
                state = substrate.get_state()

                compression_series.append(compression_ratio(state))
                activity_series.append(activity(prev_state, state))
                density_series.append(density(state))
                structure_series.append(count_structures_compression(state))

                prev_state = state.copy()
                substrate.step()

            result.compression_vs_time[1] = compression_series
            result.activity_vs_time[1] = activity_series
            result.density_vs_time[1] = density_series
            result.structure_count_vs_time[1] = structure_series
            result.depth_stats[1] = {'mean_depth': 1.0, 'max_depth': 1}

        else:
            # Run with sticky dynamics
            # Scale timesteps by depth to give equivalent "effective time"
            effective_steps = config.timesteps * depth_target

            engine = StickyEngine(substrate)
            engine.reset(seed=config.seed + depth_target)  # Reproducible but different per depth

            compression_series = []
            activity_series = []
            density_series = []
            structure_series = []
            all_depth_stats = []

            prev_state = substrate.get_state()
            sample_interval = depth_target  # Sample every depth_target steps

            for t in range(effective_steps):
                state, stats = engine.step()
                all_depth_stats.append(stats)

                # Sample at intervals to get comparable series length
                if t % sample_interval == 0:
                    compression_series.append(compression_ratio(state))
                    activity_series.append(activity(prev_state, state))
                    density_series.append(density(state))
                    structure_series.append(count_structures_compression(state))
                    prev_state = state.copy()

            result.compression_vs_time[depth_target] = compression_series
            result.activity_vs_time[depth_target] = activity_series
            result.density_vs_time[depth_target] = density_series
            result.structure_count_vs_time[depth_target] = structure_series

            # Aggregate depth stats
            mean_depths = [s['mean_depth'] for s in all_depth_stats if s['mean_depth'] > 0]
            result.depth_stats[depth_target] = {
                'mean_depth': np.mean(mean_depths) if mean_depths else 0,
                'max_depth': max(s['max_depth'] for s in all_depth_stats)
            }

    return result


def summarize_result(result: ExperimentResult) -> Dict:
    """Generate summary statistics from experiment result."""
    summary = {
        'substrate': result.config.substrate_type,
        'depths': {}
    }

    for d in result.config.depth_values:
        if d in result.compression_vs_time:
            comp = result.compression_vs_time[d]
            act = result.activity_vs_time[d]
            dens = result.density_vs_time[d]
            struct = result.structure_count_vs_time[d]

            summary['depths'][d] = {
                'compression': {
                    'mean': np.mean(comp),
                    'std': np.std(comp),
                    'final': comp[-1] if comp else 0
                },
                'activity': {
                    'mean': np.mean(act),
                    'std': np.std(act),
                    'final': act[-1] if act else 0
                },
                'density': {
                    'mean': np.mean(dens),
                    'std': np.std(dens),
                    'final': dens[-1] if dens else 0
                },
                'structures': {
                    'mean': np.mean(struct),
                    'std': np.std(struct),
                    'final': struct[-1] if struct else 0
                },
                'depth_stats': result.depth_stats.get(d, {})
            }

    return summary


# =============================================================================
# VISUALIZATION
# =============================================================================

def plot_survival_curves(results: Dict[str, ExperimentResult], save_path: str = None):
    """Plot survival curves for all substrates."""
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    metrics = [
        ('compression', 'Compression (bits/cell)', axes[0, 0]),
        ('activity', 'Activity (fraction changed)', axes[0, 1]),
        ('density', 'Density (fraction on)', axes[1, 0]),
        ('structures', 'Structure Count', axes[1, 1])
    ]

    colors = plt.cm.tab10(np.linspace(0, 1, len(results)))

    for (metric_key, metric_label, ax), color_idx in zip(metrics, range(4)):
        for (name, result), color in zip(results.items(), colors):
            depths = sorted(result.compression_vs_time.keys())

            if metric_key == 'compression':
                data_dict = result.compression_vs_time
            elif metric_key == 'activity':
                data_dict = result.activity_vs_time
            elif metric_key == 'density':
                data_dict = result.density_vs_time
            else:
                data_dict = result.structure_count_vs_time

            means = [np.mean(data_dict[d]) for d in depths]
            stds = [np.std(data_dict[d]) for d in depths]

            ax.errorbar(depths, means, yerr=stds, marker='o', label=name,
                       capsize=3, color=color)

        ax.set_xlabel('Confirmation Depth')
        ax.set_ylabel(metric_label)
        ax.set_xscale('log', base=2)
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)
        ax.set_title(f'{metric_label} vs Depth')

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved: {save_path}")

    plt.close()
    return fig


def plot_time_series(result: ExperimentResult, save_path: str = None):
    """Plot time series for a single substrate across depths."""
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    depths = sorted(result.compression_vs_time.keys())
    colors = plt.cm.viridis(np.linspace(0, 1, len(depths)))

    data_sources = [
        (result.compression_vs_time, 'Compression (bits/cell)', axes[0, 0]),
        (result.activity_vs_time, 'Activity', axes[0, 1]),
        (result.density_vs_time, 'Density', axes[1, 0]),
        (result.structure_count_vs_time, 'Structure Count', axes[1, 1])
    ]

    for data_dict, label, ax in data_sources:
        for d, color in zip(depths, colors):
            if d in data_dict:
                ax.plot(data_dict[d], label=f'd={d}', color=color, alpha=0.7)
        ax.set_xlabel('Timestep')
        ax.set_ylabel(label)
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)

    plt.suptitle(f'Time Series: {result.config.substrate_type}')
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved: {save_path}")

    plt.close()
    return fig


# =============================================================================
# MAIN EXPERIMENT SUITE
# =============================================================================

def run_baseline_suite(verbose: bool = True):
    """Run baseline experiments for all five substrates."""

    substrates = [
        ('rule_110', 110),
        ('rule_54', 54),
        ('rule_30', 30),
        ('rule_184', 184),
        ('life', None)
    ]

    results = {}

    for name, rule in substrates:
        if verbose:
            print(f"\n{'='*50}")
            print(f"Running: {name}")
            print('='*50)

        config = ExperimentConfig(
            substrate_type=name,
            rule_num=rule,
            width=200,
            height=100,
            depth_values=[1, 2, 4, 8, 16],
            timesteps=500,
            seed=42,
            pattern="random"
        )

        results[name] = run_experiment(config, verbose=verbose)

        summary = summarize_result(results[name])
        if verbose:
            print(f"\nSummary for {name}:")
            for d, stats in summary['depths'].items():
                print(f"  Depth {d}: comp={stats['compression']['mean']:.3f}, "
                      f"act={stats['activity']['mean']:.4f}, "
                      f"struct={stats['structures']['mean']:.1f}")

    return results


if __name__ == "__main__":
    print("Temporal Invariants Investigation")
    print("="*50)
    print("\nRunning baseline experiments...")

    results = run_baseline_suite(verbose=True)

    # Save results
    print("\nGenerating visualizations...")
    plot_survival_curves(results, "survival_curves.png")

    for name, result in results.items():
        plot_time_series(result, f"timeseries_{name}.png")

    print("\nBaseline experiments complete.")
