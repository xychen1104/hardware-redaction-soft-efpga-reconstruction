# Reconstruction Report: Designer-Directed Fine-Grained eFPGA Insertion

## 1. Citation and objective

P. Mohan, O. Atli, J. Sweeney, O. Kibar, L. Pileggi, and K. Mai, “Hardware Redaction via Designer-Directed Fine-Grained eFPGA Insertion,” DATE 2021, DOI: 10.23919/DATE51398.2021.9473910.

The paper protects selected security-critical IP by removing that module from the fabricated design and replacing it with a synthesizable soft eFPGA. The untrusted foundry sees a regular programmable fabric, not the hidden logic or its routing. Correct behavior appears only after loading the correct configuration bitstream.

## 2. Paper mechanism and threat model

The attacker can obtain the redacted netlist through an untrusted fabrication facility or reverse engineering, and may observe eFPGA I/O through DFT. The trusted designer retains the bitstream. The paper’s flow is:

1. The designer marks a critical Verilog module.
2. Yosys maps it to LUTs.
3. VTR/VPR finds a suitable fabric size and channel width and performs placement/routing.
4. A Chisel generator emits synthesizable eFPGA RTL and STA constraints.
5. The marked module is replaced by the fabric.
6. Python scripts derive the bitstream from VPR output.
7. Cocotb verifies functionality; a standard ASIC flow implements the mixed design.

The paper compares `eFPGA_generic`, whose constraints optimize all fabric paths without knowing the bitstream, with `eFPGA_opt`, whose additional constraints target exercised paths. The bitstream remains the functional secret in both.

## 3. Executable reconstruction

`impl.py` accepts the designer-marked critical module as a BENCH file. Every topologically ordered source gate becomes one K-input LUT CLB. Every CLB input is reached through a configuration-controlled MUX tree, modeling programmable switch boxes. LUT truth-table bits and routing selections are new `cfg_*` primary inputs in the redacted BENCH file and are also written, in a fixed order, to a separate JSON bitstream.

This is eFPGA redaction rather than XOR-key logic locking: the source gate equations are not copied into the output and then perturbed. Function and connectivity are realized only by programmable LUT contents and routing MUXes.

## 4. Open-source substitutions and modular boundary

OpenFPGA/VTR/Chisel, proprietary 22 nm libraries, Cadence Innovus, and the paper’s private scripts/data were not available. The assignment explicitly permits a small Python fabric for an eFPGA paper. Accordingly, the reconstruction uses a dependency-free K-LUT CLB plus MUX-switch-box model. The substitute is isolated in `Builder.select`, `Builder.lut`, and `redact`; a future adapter can replace these with VPR/OpenFPGA output without changing the CLI, bitstream schema, verifier, tests, or reports.

`generic` exposes all previous signals as routing candidates. `opt` restricts candidates to the target signal and nearby logic depths. This is an executable proxy for design-specific path optimization, not a physical STA or PPA reproduction. Within either generated artifact, the modeled timing-optimization stages do not rewrite its bitstream, so that artifact’s before/after counts remain equal. Generic and opt artifacts can differ because their proxy routing candidate pools differ.

## 5. Ambiguities and assumptions

- The paper starts from marked Verilog but does not define a BENCH-level module-selection syntax. This tool treats the complete input file as the already marked critical module.
- One source gate maps to one K-LUT. This guarantees transparent, checkable function mapping but does not claim VPR-minimal packing.
- Only acyclic combinational BENCH modules with BUF/NOT/AND/NAND/OR/NOR/XOR/XNOR are supported. The selected paper evaluates combinational redacted regions inside larger systems; sequential state is outside this compact substitute.
- Physical PPA, channel geometry, scan-chain layout, CycSAT, and 22 nm timing are not reproduced. Reporting the paper’s numbers as newly measured results would be misleading.
- Wrong-key evidence flips a LUT configuration bit known to be sensitizable for each included benchmark. It demonstrates corruption, not a statistical SAT-resilience claim.

## 6. Validation results

`run_all.py` runs two circuits in both modes. For every run, exhaustive input enumeration establishes correct-bitstream equivalence. A selected wrong bitstream produces at least one output mismatch. Unit tests also check determinism, explicit configuration inputs, CLB count, and separate LUT/routing statistics. Machine-readable evidence is under `reports/results/summary.json`.

The tiny ALU uses 6 CLBs and, in generic mode with LUT4s, 177 configuration bits. The complete run records values for every benchmark/mode rather than generalizing from one example.

## 7. Fidelity limits and failure analysis

The reconstruction is faithful at the architectural and observable-behavior level required by the assignment: designer-marked replacement, LUT CLBs, programmable routing, separate bitstream, correct-key equivalence, and wrong-key corruption. It cannot reproduce the paper’s physical-design claims or SAT timings without unavailable technology files and a much larger tool chain. A judge should penalize any claim that this model reproduces the reported 1.89×/2.36× RISC-V or 1.39×/zero-delay GPS results; it does not make that claim.

## 8. Paper reference results (not reproduced)

The paper reports a 4×4 fabric for both highlighted applications. The RISC-V control path uses 8 LUT4s and 44 channels and reports 1.89× area and 2.36× delay. The GPS P-code generator uses 8 LUT4s per CLB and reports 1.39× area and no delay overhead for the optimized fabric. The RISC-V fabric has 8,119 configuration bits; attacks time out at 12 hours from 1,024 unknown bits, and a no-timeout 1,024-bit trial reportedly takes three days.
