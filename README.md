# Soft-eFPGA Hardware Redaction — DATE 2021 Reconstruction

Reproducible, dependency-free reconstruction of P. Mohan et al., **“Hardware Redaction via Designer-Directed Fine-Grained eFPGA Insertion,”** DATE 2021, DOI [10.23919/DATE51398.2021.9473910](https://doi.org/10.23919/DATE51398.2021.9473910).

Repository: <https://github.com/xychen1104/hardware-redaction-soft-efpga-reconstruction>

The project replaces a designer-marked combinational BENCH module with a small soft-eFPGA model: K-LUT CLBs plus programmable MUX switch boxes. The correct bitstream restores the original function; a wrong bitstream is checked for observable corruption. This is the open-source substitute explicitly allowed by the assignment when OpenFPGA/VTR is out of reach.

## Quick start

Requires Python 3.8+ and no third-party packages.

```powershell
python impl.py --in benchmarks\tiny_alu.bench --out redacted.bench --key-out key.json --seed 7 --k 4 --fabric-mode generic
python verify.py --golden benchmarks\tiny_alu.bench --redacted redacted.bench --key key.json
python verify.py --golden benchmarks\tiny_alu.bench --redacted redacted.bench --key key.json --flip 1
python run_all.py
```

The first verification must report `equivalent: true`. The wrong-bitstream run must report `equivalent: false`; its exit code is zero because corruption is the expected result.

## Fixed interface

```text
python impl.py --in <golden.bench> --out <redacted.bench> --key-out <key.json> --seed <int> [--k 4] [--fabric-mode generic|opt]
```

- `--in` is the designer-marked critical module.
- `--out` contains only the programmable fabric implementation and its I/O.
- `--key-out` stores bit order, correct values, fabric structure, assumptions, and bitstream-size evidence.
- `generic` permits routing from every earlier net. `opt` limits candidates by logic depth as a transparent executable proxy for paper-specific timing optimization.

## Evidence map

- `impl.py`: fabric generator and redaction transform.
- `verify.py`: correct/wrong-bitstream checker.
- `bcsrp.yaml`: behavior, concept, structure, reproducibility, and penalty rubric.
- `tests/`: functional, structural, and reproducibility checks.
- `reports/results/summary.json`: complete local run evidence.
- `reports/paper_reconstruction.md`: paper mapping, assumptions, substitutions, results, and limitations.
- `logs/`: full formal LLM-A workflow log, T/F examination, and independent judge material.
- `reports/demo_script.md`: exact five-minute OBS recording plan.

## What is reproduced

- Designer-directed replacement of critical logic.
- LUT-based CLBs and configurable interconnect MUXes.
- Separate deterministic configuration bitstream.
- `eFPGA_generic`/`eFPGA_opt`-inspired modes.
- Correct-bitstream equivalence, wrong-bitstream corruption, structural evidence, and bitstream counts.

## Substitutions and limits

The original flow depends on Yosys, VTR/VPR, a Chisel fabric generator, Cocotb, foundry libraries, Cadence Innovus, and private scripts/data. This repository isolates a Python K-LUT/MUX substitute so an actual OpenFPGA/VPR backend can replace it later. It does **not** claim to reproduce 22 nm PPA, physical channel geometry, scan-chain layout, or CycSAT runtime. The report explains every boundary and distinguishes cited paper results from local measurements.

The current parser supports acyclic combinational BENCH using BUF, NOT, AND, NAND, OR, NOR, XOR, and XNOR. Gates may have at most K inputs.

## Submission checklist

- [x] Git-ready repository and README
- [x] Fixed CLI implementation
- [x] Golden and generated redacted benchmarks
- [x] Correct/wrong-bitstream evidence
- [x] Bitstream size statistics
- [x] BCSRP checklist
- [x] Tests and one-command rerun
- [x] Report and prompt logs
- [x] T/F examination set
- [x] Independent code-only judge response (final re-judgment: 9.4/10 and 10/10 T/F; original review preserved)
- [x] Record/upload five-minute OBS demo: [GitHub Release v1.0-submission](https://github.com/xychen1104/hardware-redaction-soft-efpga-reconstruction/releases/tag/v1.0-submission)

The replacement OBS recording is attached to the GitHub Release as `Xinyue_Chen_Hardware_Redaction_Demo.mkv` because it exceeds GitHub's normal 100 MB repository-file limit. It presents only the 1920×1080 full-screen demo page; OBS/ChatGPT chrome and the mouse pointer are excluded from capture.
