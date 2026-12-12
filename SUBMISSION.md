# Assignment Submission

**Student:** Xinyue Chen  
**Selected paper:** P. Mohan et al., “Hardware Redaction via Designer-Directed Fine-Grained eFPGA Insertion,” DATE 2021  
**DOI:** 10.23919/DATE51398.2021.9473910  
**Git repository:** https://github.com/xychen1104/hardware-redaction-soft-efpga-reconstruction  
**Independent judge:** 9.4/10; T/F 10/10  
**Local validation:** PASS (four benchmark/mode runs; four unit tests)

## Included deliverables

1. Implementation: `impl.py`, `verify.py`, and `run_all.py`.
2. Golden inputs and generated redacted netlists: `benchmarks/` and `reports/results/`.
3. Paper-grounded BCSRP checklist: `bcsrp.yaml`.
4. Correct- and wrong-bitstream evidence plus bitstream statistics: `reports/results/summary.json` and per-run JSON files.
5. Reconstruction report, limitations, and open-source substitution strategy: `reports/paper_reconstruction.md`.
6. Complete formal coder prompts/replies, T/F set, and unedited independent judge review: `logs/`.
7. Five-minute demonstration narration and OBS recording checklist: `reports/demo_script.md`.

## Video

Record the screen demonstration with OBS using `reports/demo_script.md`. The video must show one generation command, correct-bitstream equivalence, wrong-bitstream corruption, `python run_all.py`, and the GitHub repository. Add the final LMS/cloud video URL below before submitting if the MP4 is not accepted directly by the course platform.

**Video URL:** https://github.com/xychen1104/hardware-redaction-soft-efpga-reconstruction/releases/tag/v1.0-submission  
**Video file:** `Xinyue_Chen_Hardware_Redaction_Demo.mkv` (replacement OBS recording, approximately 5:45; full-screen and cursor-free)

## Reproduction command

```powershell
python run_all.py
```

Expected outcome: `overall` is `PASS`; every correct configuration is equivalent, every selected wrong configuration is non-equivalent, and all four unit tests pass.
