# Data Directory

This directory contains raw experimental data from the Temporal Invariants investigation.

## Files

### CHECKPOINT.json
Research state checkpoint containing:
- Current phase and status
- Core findings summary
- Model evolution history
- Key discoveries and surprises

### phase_b_data.json
Phase B closure hypothesis test results:
- Structure survival rates by type
- Closure predictions vs observations
- Mass-rate classification results

### critical_period_data.json
Phase C oscillator period sweep results:
- Survival rates by oscillator type
- Period/depth ratio analysis
- Threshold search results (none found)

### glider_rescue_data.json
Phase D glider rescue experiment results:
- Baseline survival rates
- Rescue field effects by type
- Outcome classifications (alive/captured/erased)
- Rescue delta calculations

## Data Format

All data files use JSON format with the following structure:

```json
{
  "experiment": "experiment_name",
  "parameters": {
    "depths": [...],
    "trials": N,
    ...
  },
  "results": {
    "condition_key": {
      "trials": [...],
      "mean": X,
      "std": Y
    }
  },
  "metadata": {
    "timestamp": "ISO8601",
    "code_version": "1.0.0"
  }
}
```

## Generating Data

To regenerate data from scratch:

```bash
cd ../code
python temporal_invariants.py      # Phase A
python phase_b_closure.py          # Phase B
python phase_c_critical_period.py  # Phase C
python phase_d_fast.py             # Phase D
```

## Data Integrity

Verify data integrity using checksums in `../verification/checksums.md`.

## Notes

- All data is deterministically reproducible using seeds in `../verification/seeds.json`
- Parameters used are documented in `../verification/parameters.json`
- Raw data files may be large; Git LFS recommended for version control
