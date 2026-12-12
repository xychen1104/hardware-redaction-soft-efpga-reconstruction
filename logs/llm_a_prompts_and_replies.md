# LLM-A prompt and reply log

This file preserves the formal LockForge prompts and the resulting coder conclusions. The repository files are the complete implementation response.

## System role

**Prompt.** You are LLM-A in the LockForge paper-to-code framework: a senior hardware-security researcher and Python engineer. Reconstruct Mohan et al., DATE 2021 faithfully, state assumptions, and prefer paper terminology and parameters.

**Reply.** Role accepted. The implementation will use designer-marked critical-module replacement, K-LUT CLBs, configurable routing, a separate configuration bitstream, generic/optimized modes, and explicit limitations for missing physical tools.

## Prompt 1 — overview

**Prompt.** Explain the threat model, what is inserted/removed, how configuration restores function, and the steps in order.

**Reply.** An untrusted foundry or reverse engineer sees the redacted netlist. The designer removes the security-critical module and inserts a synthesizable soft eFPGA. Yosys maps the module to LUTs; VPR sizes, places, and routes; Chisel produces fabric RTL/constraints; Python derives the bitstream; Cocotb verifies; the standard ASIC flow implements the combined design. Only the correct bitstream programs the hidden logic and routing.

## Prompt 2 — concepts and unknowns

**Prompt.** List 5–10 code-checkable concepts, parameters, benchmarks, and ambiguities.

**Reply.** Concepts C1–C8 are captured in `bcsrp.yaml`: marked module, complete replacement, K-LUT CLBs, programmable interconnect, configuration-only restoration, automatic sizing, generic/optimized variants, and reproducible bitstream. Paper parameters/examples include 4×4 fabrics, LUT4, 8 LUT4s (RISC-V example wording), 44/54 channels, and 8,119 RISC-V configuration bits. Benchmarks include a RISC-V control path, GPS P-code generator, and ISCAS’85 c432/c880/c1355/c1908 for attack scaling. Ambiguities/substitutions are listed in the report.

## Prompt 3 — BCSRP checklist

**Prompt.** Produce a checklist weighted B 40%, C 30%, S 20%, R 10%, with veto penalties.

**Reply.** See `bcsrp.yaml`. B1/B2 require correct equivalence and wrong-key corruption. Severity-3 penalties cover generic XOR locking and failed equivalence; severity-2 penalties cover missing fabric or visible critical equations.

## Prompt 4 — implementation

**Prompt.** Implement a fixed CLI that emits redacted BENCH and separate key JSON, using a permitted Python eFPGA substitute.

**Reply.** Implemented in `impl.py`, with CLI `--in --out --key-out --seed [--k] [--fabric-mode]`. `verify.py` is the fixed checker and `run_all.py` builds all evidence.

## Prompt 5 — local run

**Prompt.** Run the implementation and diagnose failures.

**Reply.** Four unit tests pass. For the tiny ALU, 8/8 input vectors match with the correct bitstream and a flipped LUT bit creates a concrete mismatch. Both supplied benchmarks pass in generic and opt modes.

## Prompt 6 — refine checklist failures

**Prompt.** Patch any missing structure, reproducibility, or reporting items.

**Reply.** Added explicit per-port route records, LUT/routing bit counts, fixed bitstream ordering, generic/opt mode metadata, assumptions, deterministic tests, a one-command evidence runner, and machine-readable reports.

## Prompt 7 — T/F questions

**Prompt.** Generate ten paper-grounded true/false questions, roughly half false.

**Reply.** The questions and answer key are in `logs/tf_questions.json`. A judge should receive only the statements and code, not the paper or answer key.
