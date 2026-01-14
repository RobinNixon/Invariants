# Data File Checksums

SHA256 checksums for all data files to ensure reproducibility and integrity.

## Raw Data Files

### Phase B Data
```
File: data/phase_b_data.json
SHA256: [To be computed after data collection]
Size: ~50KB
Description: Closure hypothesis test results
```

### Phase C Data
```
File: data/critical_period_data.json
SHA256: [To be computed after data collection]
Size: ~30KB
Description: Oscillator period sweep results
```

### Phase D Data
```
File: data/glider_rescue_data.json
SHA256: [To be computed after data collection]
Size: ~20KB
Description: Glider rescue experiment results
```

### Checkpoint File
```
File: data/CHECKPOINT.json
SHA256: [To be computed after data collection]
Size: ~5KB
Description: Research state checkpoint
```

## Figure Files

### Phase A Figures
```
survival_curves.png: [checksum]
glider_spacetime.png: [checksum]
```

### Phase B Figures
```
phase_b_results.png: [checksum]
refined_hypothesis.png: [checksum]
```

### Phase C Figures
```
critical_period_analysis.png: [checksum]
basin_of_attraction.png: [checksum]
```

### Phase D Figures
```
glider_rescue_results.png: [checksum]
```

## Verification Protocol

To verify data integrity:

```bash
# Linux/Mac
sha256sum data/*.json

# Windows (PowerShell)
Get-FileHash data/*.json -Algorithm SHA256
```

Compare output with checksums listed above.

## Notes

- Checksums should be computed on original research machine
- Any mismatch indicates potential data corruption
- Re-run experiments from code if checksums don't match
- All experiments are deterministically reproducible with provided seeds
