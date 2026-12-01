# LIBRA example: PRT neutron monitor for 1L BABY FLiBe Run 1

This example pairs a public LIBRA dataset with LIBRA's analysis code:

| | Source |
|---|---|
| Data | Zenodo [17715864](https://zenodo.org/records/17715864): *1L BABY FLiBe Run 1 PRT Detector Data* (CC-BY-4.0, about 9 MB used) |
| Code | [libra-toolbox v0.10](https://github.com/LIBRA-project/libra-toolbox) (`tritium.model.Model`, `ureg`) |
| Run metadata | [FLiBe-1L-run-1 @ 29aebf4](https://github.com/LIBRA-project/FLiBe-1L-run-1/blob/29aebf4b6a8c192a6c433b312e7a5656b5246433/data/processed_data.json): irradiation schedule, foil neutron rate, TBR, k_top |

The run-1 repository doesn't use the PRT data yet. The toolbox's `prt` reader can't open
these files because they use the newer ROSY histogram-mode layout, so
[`rosy_histogram.py`](rosy_histogram.py) adds a reader for it.

## Run

Requires Python ≥ 3.10.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/jupyter execute flibe_run1_prt_example.ipynb   # or open it in VS Code / JupyterLab
```

Run it from the repository root. On first run the notebook downloads the three Zenodo files and
`processed_data.json` into `data/`, which git ignores. It takes about 10 s. The committed
notebook already includes its outputs, and the figures are also saved in [`figures/`](figures/).

## Files

- [`flibe_run1_prt_example.ipynb`](flibe_run1_prt_example.ipynb): the example (download, calibration, monitor, tritium model)
- [`rosy_histogram.py`](rosy_histogram.py): reader for ROSY histogram-mode HDF5 files
- [`figures/`](figures/): PNGs produced by the notebook

## Results

**1. Energy scale ([figure](figures/1_alpha_calibration.png)).** Channel A resolves five Ra-226-chain
alpha lines, including a Po-210 shoulder. A linear fit gives **6.77 keV/mV + 1.75 MeV**, with residuals
under 0.05 MeV. The ROSY factory scale is 10.0 keV/mV with zero offset, so it reads Po-214
(7.687 MeV) as 8.74 MeV and Ra-226 (4.784 MeV) as 4.41 MeV. The large offset most likely comes from
energy loss in the source cover or air gap. Treat this as a check, not a final calibration. The
Am-241 run, taken the night before, lands at 5.59 MeV on the Ra-derived scale (nominal 5.486 MeV).

**2. Source monitor ([figure](figures/2_monitor_time_history.png)).** Using only the C+D singles rate,
the PRT finds the source edges at 0–1443 s and back on at 1560 s. The schedule logged in
`processed_data.json` is 0–1440 s and 1560 s, so they agree within 3 s. The PRT also shows things
the schedule doesn't record:
- a stepped high-voltage ramp of about 90 s at each turn-on;
- about 100 cps left during the 120 s pause;
- a source drift of −0.5 %/h (−2.4 % over 5.8 h).

The plateau of 5340 cps against the foil rate of 2.63e8 n/s gives about 2.0e-5 singles per source
neutron. This is a relative monitor only: singles include gammas.

**3. Tritium model ([figure](figures/3_tritium_model.png)).** `PRTShapedModel` subclasses the toolbox
`Model` and overrides `source(t)` to follow the PRT time history, normalized to the same mean
neutron rate. Compared with the constant-rate model used in run 1, the salt inventory differs by
**0.7 % of peak at most**, and cumulative release after 3 days differs by 0.25 %. The constant-rate
assumption is therefore adequate for this run's tritium analysis.

## Data caveats found

- **Counter wrap:** the per-channel `total counts` HDF5 attribute wraps at 5×10⁷. For example, Ra-226
  channel A stores 49,060,918 instead of 349,060,918. Use the sums of the `spectrum` or `rate` arrays.
- **Coincidences almost empty:** with the hardware A·B·C coincidence and an 8 ns gate, there are only
  75 coincidences in 5.9 h. The older event-list mode used in BABY run 3 allowed offline coincidence
  windows of about 100 ns with `prt.calculate_coincidence`, but histogram mode can't be re-analyzed
  that way.
- **Bursts:** short noise bursts (79 s in total, up to 30× the normal rate, mostly on A and B) are
  flagged and interpolated over.
- **Partial record:** ROSY stopped after 5.87 h of the 12 h irradiation. `BABY_FLiBe_run1_1154.h5`
  is only the first 39 min of the same acquisition and isn't needed.

## License

The code and notebook in this repository are licensed under the [Apache License 2.0](LICENSE).
The data are not stored here. The notebook downloads them from Zenodo record
[17715864](https://zenodo.org/records/17715864), which is licensed CC-BY-4.0 by the LIBRA project.
